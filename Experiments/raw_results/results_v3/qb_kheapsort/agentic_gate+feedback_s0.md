### FixAssist – qb_kheapsort
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.31s)
  - S: PASS (1.12s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` kheapsort: bug_discriminating
  - `generalize/property` For any input, kheapsort must yield exactly the elements of arr in sorted order : bug_discriminating
  - `preserve` kheapsort: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.