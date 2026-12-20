### FixAssist – qb_lcs_length
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.67s)
  - S: PASS (0.62s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/4 hợp lệ
  - `repro` lcs_length: bug_discriminating
  - `generalize/differential` lcs_length: bug_discriminating
  - `preserve` lcs_length: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve` lcs_length: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.