### FixAssist – qb_shunting_yard
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.2s)
  - S: PASS (0.94s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` shunting_yard: bug_discriminating
  - `generalize/differential` Differential against an independent reference shunting-yard implementation plus : bug_discriminating
  - `preserve` shunting_yard: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.