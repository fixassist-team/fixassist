### FixAssist – mc_013
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.95s)
  - S: PASS (0.9s)
- **Cổng 2 (ảnh hưởng):** 🟡 REVIEW
  - `round_vnd` signature: (amount: Decimal, unit: int) -> (amount: Decimal, unit: int=1); callers: 6
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` round_vnd: bug_discriminating
  - `generalize/differential` round_vnd: bug_discriminating
  - `preserve` round_vnd: preserved
  - `caller` round_vnd: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.