### FixAssist – qb_get_factors
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.68s)
  - S: PASS (0.57s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` get_factors: bug_discriminating
  - `generalize/literal` get_factors: bug_discriminating
  - `preserve` get_factors: regressed
  - `caller` get_factors: regressed

> Gợi ý tự động – người review quyết định. Không auto-merge.