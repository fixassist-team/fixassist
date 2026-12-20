### FixAssist – qb_max_sublist_sum
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.14s)
  - S: PASS (1.41s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` max_sublist_sum: bug_discriminating
  - `generalize/differential` Differential check against a brute-force maximum sublist sum oracle over many ra: bug_discriminating
  - `preserve` max_sublist_sum: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.