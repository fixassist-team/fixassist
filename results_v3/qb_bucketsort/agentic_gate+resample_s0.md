### FixAssist – qb_bucketsort
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.95s)
  - S: PASS (0.91s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` bucketsort: bug_discriminating
  - `generalize/differential` Differential oracle against sorted() over many random inputs (empty, duplicates,: bug_discriminating
  - `preserve` bucketsort: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.