### FixAssist – qb_bucketsort
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.93s)
  - S: PASS (0.97s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` bucketsort: bug_discriminating
  - `generalize/differential` Differential oracle: bucketsort must equal sorted(arr) over many random inputs p: bug_discriminating
  - `preserve` Empty input must return an empty list (works on original, must be preserved).: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.