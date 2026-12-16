### FixAssist – qb_bitcount
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (6.05s)
  - S: PASS (0.94s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` bitcount: bug_discriminating
  - `generalize/differential` Differential oracle: bitcount must equal the independent popcount bin(n).count(": bug_discriminating
  - `preserve` bitcount: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.