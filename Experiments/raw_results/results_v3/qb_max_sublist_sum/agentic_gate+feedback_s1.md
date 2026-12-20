### FixAssist – qb_max_sublist_sum
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` max_sublist_sum: failing
  - `generalize/differential` Compares against brute-force max over all contiguous sublist sums on many inputs: bug_discriminating
  - `preserve` max_sublist_sum: regressed

> Gợi ý tự động – người review quyết định. Không auto-merge.