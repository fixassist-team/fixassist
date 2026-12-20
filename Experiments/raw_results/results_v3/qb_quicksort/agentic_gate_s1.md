### FixAssist – qb_quicksort
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.93s)
  - S: PASS (0.89s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` quicksort: bug_discriminating
  - `generalize/property` Over many inputs (empty, single, duplicates, negatives, random), output must be : bug_discriminating
  - `preserve` quicksort: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.