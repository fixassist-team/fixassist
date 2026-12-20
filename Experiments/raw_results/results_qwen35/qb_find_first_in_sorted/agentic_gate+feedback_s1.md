### FixAssist – qb_find_first_in_sorted
- **Cổng 1 (bằng chứng):** `error` – ❌ chưa đủ
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 2/4 hợp lệ
  - `repro` find_first_in_sorted: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
  - `generalize/property` find_first_in_sorted: bug_discriminating
  - `preserve` find_first_in_sorted: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `generalize/differential` find_first_in_sorted: bug_discriminating

> Gợi ý tự động – người review quyết định. Không auto-merge.