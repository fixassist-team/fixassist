from __future__ import annotations
from ..schema import BugResult, Gate2Result

ICON = {"LOW": "🟢", "REVIEW": "🟡", "HIGH": "🔴", "INCONCLUSIVE": "⚪"}
FOOTER = "\n> Gợi ý tự động – người review quyết định. Không auto-merge."


def gate2_markdown(g2: Gate2Result, title: str, notes: list[str] | None = None) -> str:
    """Báo cáo chỉ Cổng 2 (dùng cho comment MR): nhãn, symbol đổi, từng caller, lý do."""
    lines = [f"### FixAssist – {title}", f"- **Cổng 2 (ảnh hưởng):** {ICON[g2.label]} {g2.label}"]
    for it in g2.items:
        lines.append(f"  - `{it.symbol}` {it.change}; callers: {len(it.callers)}")
        lines += [f"    - {c}" for c in it.callers]
    if g2.reasons:
        lines.append("- **Lý do:**")
        lines += [f"  - {r}" for r in g2.reasons]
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
    lines.append(FOOTER)
    return "\n".join(lines)
