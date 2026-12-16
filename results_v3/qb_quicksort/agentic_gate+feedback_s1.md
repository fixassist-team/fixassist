### FixAssist – qb_quicksort
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.06s)
  - S: PASS (1.0s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` quicksort: bug_discriminating
  - `generalize/property` Over many random inputs (with duplicates, negatives, empty), the output must be : bug_discriminating
  - `preserve` quicksort: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.