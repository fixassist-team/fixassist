### FixAssist – qb_get_factors
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.66s)
  - S: PASS (0.61s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 2/4 hợp lệ
  - `repro` get_factors: bug_discriminating
  - `generalize/property` get_factors: bug_discriminating
  - `preserve` get_factors: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` get_factors: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.