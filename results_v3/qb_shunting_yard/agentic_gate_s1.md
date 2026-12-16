### FixAssist – qb_shunting_yard
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.97s)
  - S: PASS (0.89s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` shunting_yard: bug_discriminating
  - `generalize/differential` Over many random infix expressions (no division), the RPN output must be a permu: bug_discriminating
  - `preserve` shunting_yard: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.