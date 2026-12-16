### FixAssist – qb_gcd
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.96s)
  - S: PASS (1.15s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` gcd: bug_discriminating
  - `generalize/differential` Differential oracle against math.gcd over many nonnegative int inputs, including: bug_discriminating
  - `preserve` gcd: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.