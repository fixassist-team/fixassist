### FixAssist – qb_bucketsort
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.07s)
  - S: PASS (1.12s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` bucketsort: bug_discriminating
  - `generalize/differential` Differential oracle: bucketsort output must equal sorted(arr) over many random v: bug_discriminating
  - `preserve` bucketsort: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.