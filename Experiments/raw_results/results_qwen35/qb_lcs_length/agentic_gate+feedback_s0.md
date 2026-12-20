### FixAssist – qb_lcs_length
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.65s)
  - S: PASS (0.61s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 5/5 hợp lệ
  - `repro` lcs_length: bug_discriminating
  - `generalize/differential` lcs_length: bug_discriminating
  - `preserve` lcs_length: preserved
  - `caller/literal` lcs_length: preserved
  - `caller/literal` lcs_length: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.