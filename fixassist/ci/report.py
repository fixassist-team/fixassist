from __future__ import annotations
from ..schema import BugResult

ICON = {"LOW": "🟢", "REVIEW": "🟡", "HIGH": "🔴", "INCONCLUSIVE": "⚪"}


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
    lines.append("\n> Gợi ý tự động – người review quyết định. Không auto-merge.")
    return "\n".join(lines)
