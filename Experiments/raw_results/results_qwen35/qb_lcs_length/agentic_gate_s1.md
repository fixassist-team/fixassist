### FixAssist – qb_lcs_length
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.64s)
  - S: PASS (0.61s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 5/5 hợp lệ
  - `repro` lcs_length: bug_discriminating
  - `generalize/differential` lcs_length: failing
  - `preserve` lcs_length: preserved
  - `caller` lcs_length: preserved
  - `preserve` lcs_length: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` lcs_length

> Gợi ý tự động – người review quyết định. Không auto-merge.