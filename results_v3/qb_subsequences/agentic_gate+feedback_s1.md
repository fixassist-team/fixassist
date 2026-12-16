### FixAssist – qb_subsequences
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.41s)
  - S: PASS (0.95s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` subsequences: bug_discriminating
  - `generalize/differential` Differential oracle against itertools.combinations over range(a,b+1): the output: bug_discriminating
  - `preserve` subsequences: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.