### FixAssist – qb_pascal
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.94s)
  - S: PASS (0.95s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` pascal: bug_discriminating
  - `generalize/differential` Differential oracle: independent Pascal's triangle construction compared against: bug_discriminating
  - `preserve` pascal: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.