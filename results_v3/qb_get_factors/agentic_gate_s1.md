### FixAssist – qb_get_factors
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.06s)
  - S: PASS (1.14s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` get_factors: bug_discriminating
  - `generalize/differential` Differential check against an independent trial-division reference over many inp: bug_discriminating
  - `preserve` get_factors: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.