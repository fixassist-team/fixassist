### FixAssist – qb_sieve
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.4s)
  - S: PASS (1.03s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` sieve: bug_discriminating
  - `generalize/differential` Differential oracle: sieve output must equal brute-force primality list for many: bug_discriminating
  - `preserve` Boundary behavior (empty result for max<2) and structural properties (sorted, un: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.