### FixAssist – qb_max_sublist_sum
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.2s)
  - S: PASS (0.94s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` max_sublist_sum: bug_discriminating
  - `generalize/differential` Differential check against brute-force max sublist sum over many inputs (empty, : bug_discriminating
  - `preserve` Behavior already correct on original code (empty, all-negative, all-positive, pr: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.