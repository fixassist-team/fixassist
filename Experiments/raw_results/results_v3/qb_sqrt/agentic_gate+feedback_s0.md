### FixAssist – qb_sqrt
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (61.3s)
  - S: PASS (0.88s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` sqrt: bug_discriminating
  - `generalize/differential` Property: for many x >= 1 and eps > 0, sqrt(x, eps) must lie in [sqrt(x)-eps, sq: bug_discriminating
  - `preserve` sqrt: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.