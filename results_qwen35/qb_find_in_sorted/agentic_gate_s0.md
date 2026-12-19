### FixAssist – qb_find_in_sorted
- **Cổng 1 (bằng chứng):** `error` – ❌ chưa đủ
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 0/4 hợp lệ
  - `repro` find_in_sorted: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
  - `generalize/property` find_in_sorted: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
  - `preserve` find_in_sorted: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` find_in_sorted: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.