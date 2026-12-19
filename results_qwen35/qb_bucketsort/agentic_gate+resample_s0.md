### FixAssist – qb_bucketsort
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.64s)
  - S: PASS (0.61s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/5 hợp lệ
  - `repro` bucketsort: bug_discriminating
  - `generalize/property` bucketsort: bug_discriminating
  - `preserve` bucketsort: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` bucketsort: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `repro` bucketsort: bug_discriminating

> Gợi ý tự động – người review quyết định. Không auto-merge.