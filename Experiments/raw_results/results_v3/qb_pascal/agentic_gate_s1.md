### FixAssist – qb_pascal
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.11s)
  - S: PASS (1.18s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` pascal: bug_discriminating
  - `generalize/differential` Differential oracle: each row r of Pascal's triangle has r+1 entries equal to bi: bug_discriminating
  - `preserve` pascal: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.