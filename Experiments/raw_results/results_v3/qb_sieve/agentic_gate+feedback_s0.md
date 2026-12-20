### FixAssist – qb_sieve
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.98s)
  - S: PASS (1.06s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` sieve: bug_discriminating
  - `generalize/differential` Differential oracle: sieve(max) must equal brute-force primality list for many b: bug_discriminating
  - `preserve` sieve: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.