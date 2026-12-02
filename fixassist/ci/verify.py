"""Chế độ verify: dev đã sửa, bot kiểm chứng. Fixer được thay bằng diff có sẵn của commit (1 vòng, không feedback);
validator agent viết check từ message, Cổng 1 chạy repro tại B và S = B + diff, Cổng 2 trên cùng diff.

Kết luận luôn trung lập: bot không tạo được bằng chứng ≠ commit sai (validator có thể viết assert sai)."""
from __future__ import annotations
import re, time
from dataclasses import replace
from ..config import Config
from ..gate1_bsg import Worktree
from ..schema import BugResult, BugSpec, Patch
from ..validate.fixed import best_repro
from ..validate.generated import regression_feedback
from .gate_mr import analyze
from .report import ICON

VERDICTS = {
    "evidence": "✅ có bằng chứng: test repro FAIL trước commit, PASS sau commit",
    "regressed": "⚠️ repro qua nhưng một check giữ hành vi cũ bị phá sau commit",
    "unconfirmed": "❓ test repro vẫn FAIL sau commit: commit chưa sửa hết, hoặc test do bot viết sai, cần người xem",
    "no_repro": "⚪ không tự tạo được test tái hiện (FAIL trên code cũ) từ message",
    "error": "⚪ lỗi môi trường khi áp diff hoặc chạy test",
}


def shrink_diff(diff: str) -> str:
    """Diff cho prompt validator: giữ nguyên phần file .py, thay phần file khác (JSON/data/prompt) bằng 1 dòng tóm tắt.
    Patch áp để chạy test vẫn là diff đầy đủ; validator gửi lại prompt ở mỗi lượt nên 1 file data 20k dòng = hàng triệu token."""
    out = []
    for part in re.split(r"(?m)^(?=diff --git )", diff):
        m = re.match(r"diff --git a/(\S+) b/(\S+)", part)
        if not m or m[2].endswith(".py"):
            out.append(part)
            continue
        lines = part.splitlines()
        add = sum(1 for x in lines if x.startswith("+") and not x.startswith("+++"))
        rem = sum(1 for x in lines if x.startswith("-") and not x.startswith("---"))
        out.append(f"{lines[0]}\n# (file không phải .py: +{add}/-{rem} dòng, đã lược; đọc bằng read_file nếu cần)\n")
    return "".join(out)


def verify(cfg: Config, bug: BugSpec, diff: str, **kw) -> BugResult:
    """`kw` chuyển tiếp cho run_agentic (vd `validator=` giả trong test)."""
    from ..agentic.graph import run_agentic                         # cần `pip install -e ".[agentic]"`
    from ..agentic.validator import stateful_validator
    t0 = time.time()

    def fixer(c, b, wd, feedback, attempt=1):
        return Patch(bug_id=b.id, diff=diff, test_code="", rationale="diff có sẵn của commit")

    inner = kw.pop("validator", None) or stateful_validator()

    def validator(c, b, wd, d, changed):
        return inner(c, b, wd, shrink_diff(d), changed)

    with Worktree(cfg.repo, bug.B) as wt:
        s = run_agentic(replace(cfg, max_attempts=1), bug, wt, fixer=fixer, validator=validator, **kw)
    checks = s.get("checks", [])
    repro = best_repro(checks)
    g2 = analyze(cfg.repo, bug.B, s["patch"].diff, cfg.scope_dirs).result
    return BugResult(bug_id=bug.id, mode="verify", seed=0, patch=replace(s["patch"], test_code=repro.code if repro else ""),
                     gate1=s.get("gate1"), gate2=g2, fixed=None, proposed=bool(s.get("proposed")),
                     seconds=round(time.time() - t0, 1), checks=checks, engine="verify")


def verdict(r: BugResult) -> str:
    g1 = r.gate1
    if g1 is None:
        return "error"                                              # precheck: diff không áp được tại B
    if g1.role == "bug_discriminating":
        return "regressed" if regression_feedback(r.checks) else "evidence"
    if g1.role == "failing":
        return "unconfirmed"
    if g1.role == "error" and g1.runs:
        return "error"
    return "no_repro"


def verify_markdown(r: BugResult, subject: str) -> str:
    v = verdict(r)
    lines = [f"#### `{r.bug_id}` {subject}", f"- **Kết luận:** {VERDICTS[v]}"]
    if r.gate2:
        lines.append(f"- **Cổng 2:** {ICON[r.gate2.label]} {r.gate2.label}"
                     + "".join(f"; `{it.symbol}` {it.change}" for it in r.gate2.items[:3]))
    if r.checks:
        lines.append(f"- **Check do bot viết:** {sum(bool(c.valid) for c in r.checks)}/{len(r.checks)} hợp lệ tại code cũ")
        for c in r.checks:
            res = (c.role or "chưa chạy S") if c.valid else f"loại – {c.reject_reason.splitlines()[0][:120]}"
            lines.append(f"  - `{c.kind}` {(c.target or c.rationale)[:100]}: {res}")
    if r.patch and r.patch.test_code:
        lines += ["", "<details><summary>Test repro do bot viết</summary>", "", "```python",
                  r.patch.test_code.rstrip(), "```", "</details>"]
    lines.append(f"\n<sub>{r.patch.tokens if r.patch else 0} tokens · {r.seconds}s</sub>")
    return "\n".join(lines)
