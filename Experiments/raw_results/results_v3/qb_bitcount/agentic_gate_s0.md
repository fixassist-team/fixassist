### FixAssist – qb_bitcount
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (61.1s)
  - S: PASS (1.08s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` bitcount: bug_discriminating
  - `generalize/differential` Differential oracle: bitcount(n) must equal the number of '1' digits in bin(n) a: bug_discriminating
  - `preserve` bitcount: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.