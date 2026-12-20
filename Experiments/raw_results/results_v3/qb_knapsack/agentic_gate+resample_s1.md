### FixAssist – qb_knapsack
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.23s)
  - S: PASS (1.14s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` knapsack: bug_discriminating
  - `generalize/differential` Differential check against a brute-force reference over many inputs, including i: bug_discriminating
  - `preserve` Docstring example and non-boundary cases (empty items, oversized item, normal co: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.