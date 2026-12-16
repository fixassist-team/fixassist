### FixAssist – qb_mergesort
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.22s)
  - S: PASS (0.93s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` mergesort: bug_discriminating
  - `generalize/differential` Over many inputs (empty, singleton, duplicates, negatives, random), mergesort ou: bug_discriminating
  - `preserve` mergesort: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.