### FixAssist – qb_pascal
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.36s)
  - S: PASS (0.93s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` pascal: bug_discriminating
  - `generalize/differential` Differential oracle against math.comb: every entry of row r must equal C(r,c), r: bug_discriminating
  - `preserve` pascal: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.