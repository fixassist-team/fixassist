"""Cổng 2 lai: rule AST (impact.gate2) + LLM phân loại nhãn ở những ca rule yếu.

Rule chỉ so danh sách tham số và thử "bind" lời gọi, nên không thấy lỗi ngữ nghĩa: đổi thứ tự tham số
mà caller truyền theo vị trí (mc_012), đổi kiểu trả về (mc_015), gọi động... LLM được hỏi ở các ca đó.

Kết hợp (an toàn, giải thích được):
  - rule HIGH        → LLM KIỂM CHỨNG: đồng ý → giữ HIGH (+ caller gãy ngữ nghĩa LLM tìm thêm);
                       chỉ được HẠ khi confidence ≥ min_conf_down (mặc định 0.9) VÀ LLM chỉ rõ MỌI caller rule
                       đánh HIGH là an toàn (`safe_callers`); hạ tối đa về REVIEW (chữ ký đã đổi là sự thật).
                       Không đủ bằng chứng → giữ HIGH, ghi ý kiến LLM vào lý do cho reviewer.
  - rule LOW/REVIEW  → LLM chỉ được NÂNG nhãn (không hạ) khi confidence ≥ min_conf
  - rule INCONCLUSIVE→ lấy nhãn LLM nếu đủ tự tin, ngược lại giữ INCONCLUSIVE
  - LLM muốn ra HIGH phải chỉ đúng `file:line` caller có thật (lấy từ AST); vị trí bịa bị loại
  - LLM lỗi / trả JSON hỏng → giữ nhãn rule
Dòng do LLM thêm vào `reasons` có tiền tố "LLM: "; caller HIGH do LLM phát hiện có dòng "GỢI Ý: ..." như rule.
"""
from __future__ import annotations
import ast, difflib, json, re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable
from ..schema import Gate2Result
from .impact import HIGH, HINT_PREFIX, INCONCLUSIVE, LOW, REVIEW, _SEVERITY, _defs, find_callers, gate2

LLM_PREFIX = "LLM: "
PROMPT = (Path(__file__).resolve().parents[2] / "prompts" / "gate2_judge_v1.txt").read_text(encoding="utf-8")
DEFAULT_CONSULT = (HIGH, REVIEW, INCONCLUSIVE)
MIN_CONF_DOWN = 0.9
MAX_DIFF_CHARS = 6000
MAX_CALLERS = 30


@dataclass
class Verdict:
    label: str
    confidence: float
    reason: str
    broken_callers: list[str] = field(default_factory=list)
    safe_callers: list[str] = field(default_factory=list)
    tokens: int = 0


Judge = Callable[[str], tuple[str, int]]          # prompt → (văn bản trả lời, tokens)


def langchain_judge(llm) -> Judge:
    """Bọc chat model LangChain (vd fixassist.agentic.llm.chat_model(cfg)) thành Judge."""
    def judge(prompt: str) -> tuple[str, int]:
        msg = llm.invoke([{"role": "user", "content": prompt}])
        tokens = (getattr(msg, "usage_metadata", None) or {}).get("total_tokens", 0)
        return str(getattr(msg, "text", None) or msg.content), tokens
    return judge


def judge_from_config(cfg) -> Judge:
    from ..agentic.llm import chat_model           # import muộn: chỉ cần langchain khi bật LLM
    return langchain_judge(chat_model(cfg))


# ---------------------------------------------------------------- ngữ cảnh cho LLM

def _touched(before: str, after: str) -> list[str]:
    """Symbol public giữ nguyên signature nhưng thân hàm đổi (vd đổi kiểu trả về)."""
    def nodes(src: str) -> dict[str, str]:
        out = {}
        for n in ast.parse(src).body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                out[n.name] = ast.dump(n)
            elif isinstance(n, ast.ClassDef):
                for s in n.body:
                    if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef)) and not s.name.startswith("_"):
                        out[f"{n.name}.{s.name}"] = ast.dump(s)
        return out
    a, b = nodes(before), nodes(after)
    return [k for k in a if k in b and a[k] != b[k]]


def _snippet(repo: Path, loc: str, ctx: int = 2) -> str:
    f, _, line = loc.rpartition(":")
    try:
        lines = (repo / f).read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return f"{loc}: (không đọc được)"
    i = int(line) - 1
    body = [f"{'>>' if k == i else '  '} {k + 1}: {lines[k]}" for k in range(max(i - ctx, 0), min(i + ctx + 1, len(lines)))]
    return f"{loc}\n" + "\n".join(body)


def collect_context(repo: Path, files_before: dict[str, str], files_after: dict[str, str], rule: Gate2Result,
                    scope_dirs: list[str] | None, include_touched: bool) -> tuple[str, dict[str, str]]:
    """Trả (diff before→after, {file:line: đoạn code quanh lời gọi}) của các symbol bị đổi."""
    diff = []
    for f, before in files_before.items():
        after = files_after.get(f, "")
        diff += difflib.unified_diff(before.splitlines(), after.splitlines(), f"a/{f}", f"b/{f}", lineterm="", n=2)
    locs: list[str] = []
    for it in rule.items:
        locs += [c.split(" [", 1)[0] for c in it.callers]
    if include_touched:
        for f, before in files_before.items():
            after = files_after.get(f)
            if after is None:
                continue
            try:
                defs = _defs(after)
                touched = _touched(before, after)
            except SyntaxError:
                continue
            for sym in touched:
                locs += [loc for loc, _, _ in find_callers(repo, sym, scope_dirs, module=f,
                                                           before=defs.get(sym), after=defs.get(sym))]
    uniq = list(dict.fromkeys(locs))[:MAX_CALLERS]
    return "\n".join(diff)[:MAX_DIFF_CHARS], {loc: _snippet(repo, loc) for loc in uniq}


# ---------------------------------------------------------------- hỏi LLM + kết hợp

def parse_verdict(text: str) -> Verdict | None:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return None
    try:
        d = json.loads(m.group(0))
        label = str(d["label"]).upper()
        if label not in (LOW, REVIEW, HIGH):
            return None
        conf = min(max(float(d.get("confidence", 0)), 0.0), 1.0)
        return Verdict(label, conf, str(d.get("reason", "")).strip(), [str(x) for x in d.get("broken_callers") or []],
                       [str(x) for x in d.get("safe_callers") or []])
    except (ValueError, KeyError, TypeError):
        return None


def combine(rule_label: str, v: Verdict | None, known: dict[str, str], min_conf: float,
            rule_high: list[str] | None = None, min_conf_down: float = MIN_CONF_DOWN) -> tuple[str, list[str], str]:
    """Trả (nhãn cuối, caller gãy hợp lệ do LLM chỉ ra, giải thích). `rule_high`: vị trí rule đánh HIGH."""
    if v is None:
        return rule_label, [], "không đọc được câu trả lời của LLM → giữ nhãn rule"
    cited = [c for c in v.broken_callers if c in known]
    fake = [c for c in v.broken_callers + v.safe_callers if c not in known]
    note = f" (bỏ vị trí không có thật: {', '.join(fake)})" if fake else ""
    if rule_label == HIGH:
        return _verify_high(v, cited, rule_high or [], min_conf_down, note)
    if v.confidence < min_conf:
        return rule_label, [], f"LLM chưa đủ tự tin ({v.confidence:.2f} < {min_conf}) → giữ nhãn rule"
    if v.label == HIGH and not cited:
        return rule_label, [], "LLM ra HIGH nhưng không chỉ được caller có thật → giữ nhãn rule" + note
    if rule_label == INCONCLUSIVE:
        return v.label, cited if v.label == HIGH else [], f"rule không phân tích được → theo LLM{note}"
    if _SEVERITY[v.label] > _SEVERITY[rule_label]:
        return v.label, cited if v.label == HIGH else [], f"LLM nâng {rule_label} → {v.label}{note}"
    return rule_label, [], f"LLM ra {v.label}, không cao hơn rule → giữ {rule_label}{note}"


def _verify_high(v: Verdict, cited: list[str], rule_high: list[str], min_conf_down: float,
                 note: str) -> tuple[str, list[str], str]:
    """Rule ra HIGH: LLM xác nhận, hoặc hạ khi đủ bằng chứng cho TỪNG caller rule đánh HIGH."""
    extra = [c for c in cited if c not in rule_high]           # caller gãy ngữ nghĩa rule chưa thấy
    if v.label == HIGH:
        return HIGH, extra, f"LLM xác nhận HIGH{note}"
    unsafe = [c for c in rule_high if c not in v.safe_callers]
    if v.confidence >= min_conf_down and not unsafe:
        down = v.label if _SEVERITY[v.label] >= _SEVERITY[REVIEW] else REVIEW
        return down, [], f"LLM hạ HIGH → {down}: mọi caller rule đánh HIGH được xác nhận an toàn{note}"
    why = (f"confidence {v.confidence:.2f} < {min_conf_down}" if v.confidence < min_conf_down
           else f"chưa giải thích được caller {', '.join(unsafe)}")
    return HIGH, [], f"LLM cho là {v.label} nhưng chưa đủ bằng chứng để hạ ({why}) → giữ HIGH{note}"


def gate2_hybrid(repo: Path, files_before: dict[str, str], files_after: dict[str, str],
                 scope_dirs: list[str] | None = None, judge: Judge | None = None,
                 consult: tuple[str, ...] = DEFAULT_CONSULT, min_conf: float = 0.6,
                 min_conf_down: float = MIN_CONF_DOWN) -> Gate2Result:
    repo = Path(repo)
    rule = gate2(repo, files_before, files_after, scope_dirs)
    if judge is None or rule.label not in consult:
        return rule
    rule_high = [c.split(" [", 1)[0] for it in rule.items for c in it.callers if " [HIGH] " in c]
    diff, known = collect_context(repo, files_before, files_after, rule, scope_dirs, include_touched=LOW in consult)
    if not known and rule.label != INCONCLUSIVE:
        rule.reasons.append(f"{LLM_PREFIX}không có caller nào để LLM xét → giữ {rule.label}")
        return rule
    prompt = PROMPT.format(rule_label=rule.label, rule_reasons="\n".join(f"- {r}" for r in rule.reasons) or "-",
                           diff=diff or "(trống)", callers="\n\n".join(known.values()) or "(không tìm thấy caller)")
    try:
        text, tokens = judge(prompt)
        v = parse_verdict(text)
    except Exception as e:                      # noqa: BLE001 – LLM lỗi không được làm hỏng cổng
        rule.reasons.append(f"{LLM_PREFIX}lỗi khi gọi LLM ({type(e).__name__}: {e}) → giữ {rule.label}")
        return rule
    label, broken, why = combine(rule.label, v, known, min_conf, rule_high, min_conf_down)
    detail = f" – {v.label} ({v.confidence:.2f}): {v.reason}" if v else ""
    kept = [r for r in rule.reasons if not (label != LOW and r.startswith(f"{LOW}:"))]
    if rule.label == HIGH and label != HIGH:         # đã hạ: caller không còn "cần sửa" → bỏ checklist gợi ý
        kept = [r for r in kept if not r.startswith(HINT_PREFIX)]
    reasons = kept + [f"{LLM_PREFIX}{why}{detail} [tokens={tokens}]"]
    for loc in broken:
        line = known[loc].splitlines()
        call = next((s.split(": ", 1)[1].strip() for s in line if s.startswith(">>")), "")
        reasons.append(f"{HIGH}: {LLM_PREFIX}caller gãy về ngữ nghĩa @ {loc}")
        reasons.append(f"{HINT_PREFIX}{loc} `{call[:80]}` → rà lại theo nhận định của LLM: {v.reason}")
    return Gate2Result(label=label, items=rule.items, reasons=reasons)
