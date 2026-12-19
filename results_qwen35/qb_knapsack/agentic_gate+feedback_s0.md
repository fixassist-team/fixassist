### FixAssist – qb_knapsack
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.65s)
  - S: PASS (0.61s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` knapsack: bug_discriminating
  - `generalize/differential` knapsack: bug_discriminating
  - `preserve` knapsack: preserved
  - `caller` knapsack: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.