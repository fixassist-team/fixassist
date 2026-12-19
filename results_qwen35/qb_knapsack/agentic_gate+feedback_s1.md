### FixAssist – qb_knapsack
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/5 hợp lệ
  - `repro` knapsack: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
  - `generalize/property` knapsack: failing
  - `preserve` knapsack: regressed
  - `caller` knapsack: regressed
  - `generalize/differential` knapsack: failing
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 2 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` knapsack
  - `generalize/differential` knapsack

> Gợi ý tự động – người review quyết định. Không auto-merge.