### FixAssist – qb_subsequences
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.01s)
  - S: PASS (1.13s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` subsequences: bug_discriminating
  - `generalize/differential` Differential oracle: for many inputs (positive/negative/boundary a,b and k), sub: bug_discriminating
  - `preserve` subsequences: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.