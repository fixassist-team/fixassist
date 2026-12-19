### FixAssist – qb_quicksort
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.68s)
  - S: PASS (0.64s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/4 hợp lệ
  - `repro` quicksort: bug_discriminating
  - `generalize/property` quicksort: bug_discriminating
  - `preserve` quicksort: preserved
  - `caller` quicksort: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.