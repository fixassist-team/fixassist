### FixAssist – qb_get_factors
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.02s)
  - S: PASS (0.94s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` get_factors: bug_discriminating
  - `generalize/differential` Differential against an independent trial-division reference over many inputs, p: bug_discriminating
  - `preserve` The base case n=1 returning [] is correct behavior that the fix must not change.: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.