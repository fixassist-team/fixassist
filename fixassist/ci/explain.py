"""Diễn giải bằng lời kết quả verify cho mail/report (prompts/explain_v2.txt): bot đã kiểm tra gì, đã chứng minh gì (✅),
còn chưa đạt gì + nhận định + gợi ý (❓/⚠️). LLM chỉ viết các ô chữ; kết luận và số liệu luôn lấy từ harness."""
from __future__ import annotations
import json, logging, re
from pathlib import Path
from ..config import Config
from ..schema import BugResult, GeneratedCheck
from ..validate.fixed import check_run

log = logging.getLogger(__name__)
PROMPT = (Path(__file__).resolve().parents[2] / "prompts" / "explain_v2.txt").read_text(encoding="utf-8")  # owner #2
FAILED_RE = re.compile(r"^FAILED \S+?::(\w+)(?: - (.*))?$", re.M)
MAX_DIFF, MAX_TEST = 15000, 8000            # ký tự; ~4k + 2k token
FIELDS = {"checked": "", "proved": "", "still_wrong": [], "assessment": "", "next_step": ""}
DESCRIBED = ("evidence", "unconfirmed", "regressed")


def counts(c: GeneratedCheck) -> tuple[int, int]:
    """(số hàm test PASS, tổng) của check tại S, đọc dòng tổng kết pytest."""
    s = check_run(c, "S")
    tail = s.log_tail if s else ""
    n = {k: int(v) for v, k in re.findall(r"(\d+) (passed|failed|error)", tail)}
    passed = n.get("passed", 0)
    return passed, passed + n.get("failed", 0) + n.get("error", 0)


def pass_counts(r: BugResult) -> tuple[int, int]:
    pairs = [counts(c) for c in r.checks if c.valid]
    return sum(p for p, _ in pairs), sum(t for _, t in pairs)


def failing_tests(r: BugResult) -> list[tuple[GeneratedCheck, list[tuple[str, str]]]]:
    """Check làm nên kết luận ❓/⚠️ (repro vẫn FAIL tại S, preserve/caller bị phá) + (tên hàm, lỗi) lấy từ log S."""
    out = []
    for c in r.checks:
        if not c.valid or not ((c.kind == "repro" and c.role == "failing") or (c.kind != "repro" and c.role == "regressed")):
            continue
        s = check_run(c, "S")
        fails = [(m[1], (m[2] or "").strip()) for m in FAILED_RE.finditer(s.log_tail if s else "")]
        out.append((c, fails or [("(không rõ tên)", (s.log_tail if s else "")[-300:])]))
    return out


SOURCE = {"commit": "Message của commit (dev mô tả lỗi/thay đổi)", "bản vá": "Mô tả lỗi trong issue (người báo lỗi viết)"}


def build_prompt(r: BugResult, verdict: str, message: str, diff: str, change: str = "commit") -> str:
    """`change`: "commit" (verify: commit của dev) hoặc "bản vá" (intake: bản vá do bot sinh)."""
    valid = [c for c in r.checks if c.valid]
    checks = "\n".join(f"- [{c.kind}] {c.rationale[:300]} → sau commit {'%d/%d test đạt' % counts(c)}" for c in valid)
    groups = failing_tests(r)
    failures = "\n".join(f"- [{c.kind}] {name}: {err[:300]}" for c, fs in groups for name, err in fs)
    test_code = "\n\n# ----- file khác -----\n".join(c.code for c, _ in groups)
    if test_code:
        failures += f"\n\nCode các test còn FAIL (có thể bị cắt):\n```python\n{test_code[:MAX_TEST]}\n```"
    return PROMPT.format(verdict=verdict, message=message, diff=diff[:MAX_DIFF], checks=checks or "(không có)",
                         failures=failures or "(không có)", change=change, source=SOURCE.get(change, SOURCE["commit"]))


def parse(text: str) -> dict:
    """JSON trong câu trả lời → đủ các trường FIELDS (thiếu/sai kiểu → giá trị rỗng)."""
    m = re.search(r"\{.*\}", text, re.S)
    try:
        d = json.loads(m[0]) if m else {}
    except json.JSONDecodeError:
        d = {}
    out = {k: d.get(k, v) for k, v in FIELDS.items()}
    out["still_wrong"] = [str(x) for x in out["still_wrong"]] if isinstance(out["still_wrong"], list) else []
    return {k: (v.strip() if isinstance(v, str) else v) for k, v in out.items()}


def describe(cfg: Config, r: BugResult, verdict: str, message: str, diff: str, llm=None,
             change: str = "commit") -> tuple[str, int]:
    """(JSON các ô chữ, tokens). "" nếu kết luận không cần diễn giải hoặc gọi LLM lỗi (mail vẫn đủ số liệu)."""
    if verdict not in DESCRIBED:
        return "", 0
    try:
        from langchain_core.messages import HumanMessage
        from ..agentic.llm import chat_model
        m = (llm or chat_model(cfg)).invoke([HumanMessage(build_prompt(r, verdict, message, diff, change))])
        fields = parse(str(m.content))
        return json.dumps(fields, ensure_ascii=False), (getattr(m, "usage_metadata", None) or {}).get("total_tokens", 0)
    except Exception as e:
        log.warning("%s describe lỗi: %r", r.bug_id, e)
        return "", 0


def fields_of(r: BugResult) -> dict:
    """Các ô chữ đã lưu trong BugResult.explanation (JSON); bản cũ dạng chữ thường → đưa vào assessment."""
    if not r.explanation:
        return dict(FIELDS)
    try:
        return {**FIELDS, **json.loads(r.explanation)}
    except json.JSONDecodeError:
        return {**FIELDS, "assessment": r.explanation}
