from __future__ import annotations
from ..gate2_impact.impact import HINT_PREFIX, caller_hints
from ..schema import BugResult, Gate2Result
from ..validate.generated import generalize_advisory

ICON = {"LOW": "🟢", "REVIEW": "🟡", "HIGH": "🔴", "INCONCLUSIVE": "⚪"}
FOOTER = "\n> Gợi ý tự động – người review quyết định. Không auto-merge."


def _hint_lines(g2: Gate2Result) -> list[str]:
    hints = caller_hints(g2)
    if not hints:
        return []
    return [f"- **Caller cần rà/sửa ({len(hints)}):**"] + [f"  - [ ] {h}" for h in hints]


def gate2_markdown(g2: Gate2Result, title: str, notes: list[str] | None = None) -> str:
    """Báo cáo chỉ Cổng 2 (dùng cho comment MR): nhãn, symbol đổi, từng caller, lý do."""
    lines = [f"### FixAssist – {title}", f"- **Cổng 2 (ảnh hưởng):** {ICON[g2.label]} {g2.label}"]
    for it in g2.items:
        lines.append(f"  - `{it.symbol}` {it.change}; callers: {len(it.callers)}")
        lines += [f"    - {c}" for c in it.callers]
    lines += _hint_lines(g2)
    reasons = [r for r in g2.reasons if not r.startswith(HINT_PREFIX)]
    if reasons:
        lines.append("- **Lý do:**")
        lines += [f"  - {r}" for r in reasons]
    if not g2.items and not g2.reasons:
        lines.append("  - không có thay đổi signature public")
    lines += [f"- {n}" for n in (notes or [])]
    lines.append(FOOTER)
    return "\n".join(lines)


def to_markdown(r: BugResult) -> str:
    lines = [f"### FixAssist – {r.bug_id}"]
    if r.gate1:
        lines.append(f"- **Cổng 1 (bằng chứng):** `{r.gate1.role}` – {'✅ hợp lệ' if r.gate1.ok else '❌ chưa đủ'}")
        for t in r.gate1.runs:
            lines.append(f"  - {t.state}: {'PASS' if t.passed else 'FAIL'} ({t.seconds}s)")
    if r.gate2:
        lines.append(f"- **Cổng 2 (ảnh hưởng):** {ICON[r.gate2.label]} {r.gate2.label}")
        for it in r.gate2.items:
            lines.append(f"  - `{it.symbol}` {it.change}; callers: {len(it.callers)}")
        lines += _hint_lines(r.gate2)
    if r.checks:
        lines.append(f"- **Check do validator sinh:** {sum(bool(c.valid) for c in r.checks)}/{len(r.checks)} hợp lệ")
        for c in r.checks:
            res = c.role if c.valid else f"loại – {c.reject_reason.splitlines()[0]}"
            kind = f"{c.kind}/{c.method}" if c.method else c.kind
            lines.append(f"  - `{kind}` {c.target or c.rationale[:80]}: {res}")
    advisory = generalize_advisory(r.checks)      # cảnh báo overfit (kể cả khi không chặn cứng) để người review thấy
    if advisory:
        lines += ["- **Cảnh báo tổng quát (advisory):**"] + [f"  {ln}" for ln in advisory.splitlines()]
    lines.append(FOOTER)
    return "\n".join(lines)
