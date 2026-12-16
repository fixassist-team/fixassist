### FixAssist – mc_013
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.29s)
  - S: PASS (1.11s)
- **Cổng 2 (ảnh hưởng):** 🟡 REVIEW
  - `round_vnd` signature: (amount: Decimal, unit: int) -> (amount: Decimal, unit: int=1); callers: 6
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` compute_payout / round_vnd: bug_discriminating
  - `generalize/differential` round_vnd: bug_discriminating
  - `preserve` round_vnd, line_total, format_vnd: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.