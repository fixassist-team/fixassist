### FixAssist – qb_sieve
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.66s)
  - S: PASS (0.58s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` sieve: bug_discriminating
  - `generalize/differential` sieve: bug_discriminating
  - `preserve` sieve: preserved
  - `caller` sieve: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.