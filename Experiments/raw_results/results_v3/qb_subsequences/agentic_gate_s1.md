### FixAssist – qb_subsequences
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.11s)
  - S: PASS (1.15s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` subsequences: bug_discriminating
  - `generalize/differential` Differential oracle: for many (a,b,k) with positive k, the output must equal all: bug_discriminating
  - `preserve` When k exceeds the number of available values in [a,b] (including a>b), the resu: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.