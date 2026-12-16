### FixAssist – qb_gcd
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.24s)
  - S: PASS (1.2s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` gcd: bug_discriminating
  - `generalize/differential` Differential check against math.gcd over many inputs including zero, equal, copr: bug_discriminating
  - `preserve` gcd: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.