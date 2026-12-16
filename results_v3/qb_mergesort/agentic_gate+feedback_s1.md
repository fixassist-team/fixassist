### FixAssist – qb_mergesort
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.06s)
  - S: PASS (1.42s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` mergesort: bug_discriminating
  - `generalize/differential` Over many inputs (empty, single, negatives, duplicates, reversed, random), merge: bug_discriminating
  - `preserve` mergesort: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.