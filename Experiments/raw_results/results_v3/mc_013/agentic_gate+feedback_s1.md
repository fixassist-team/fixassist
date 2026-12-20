### FixAssist – mc_013
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.38s)
  - S: PASS (1.23s)
- **Cổng 2 (ảnh hưởng):** 🟡 REVIEW
  - `round_vnd` signature: (amount: Decimal, unit: int) -> (amount: Decimal, unit: int=1); callers: 6
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` compute_payout / round_vnd: bug_discriminating
  - `generalize/differential` Default unit must round to whole dong with ROUND_HALF_UP over many inputs (diffe: bug_discriminating
  - `preserve` Explicit-unit rounding and formatting behavior must not change.: preserved
  - `caller` Callers of round_vnd that pass unit explicitly (line_total, total_cost, format_v: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.