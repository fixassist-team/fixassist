### FixAssist – qb_sieve
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.64s)
  - S: PASS (0.61s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/5 hợp lệ
  - `repro` sieve: bug_discriminating
  - `generalize/differential` sieve: bug_discriminating
  - `preserve` sieve: preserved
  - `caller` sieve: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `repro` sieve: bug_discriminating

> Gợi ý tự động – người review quyết định. Không auto-merge.