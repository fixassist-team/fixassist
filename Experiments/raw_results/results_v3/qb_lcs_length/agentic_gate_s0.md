### FixAssist – qb_lcs_length
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.11s)
  - S: PASS (1.13s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` lcs_length: bug_discriminating
  - `generalize/differential` Differential check against an independent brute-force longest-common-substring o: bug_discriminating
  - `preserve` lcs_length: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.