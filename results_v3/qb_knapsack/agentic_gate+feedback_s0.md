### FixAssist – qb_knapsack
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.04s)
  - S: PASS (1.07s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` knapsack: bug_discriminating
  - `generalize/differential` Differential check against an independent brute-force 0/1 knapsack oracle over m: bug_discriminating
  - `preserve` knapsack: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.