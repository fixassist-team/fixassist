### FixAssist – qb_sqrt
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (61.05s)
  - S: PASS (1.04s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` sqrt: bug_discriminating
  - `generalize/property` Property: for many inputs with x >= 1 and epsilon > 0, sqrt(x, epsilon) must lie: bug_discriminating
  - `preserve` sqrt: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.