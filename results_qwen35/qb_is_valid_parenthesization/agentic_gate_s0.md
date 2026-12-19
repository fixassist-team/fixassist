### FixAssist – qb_is_valid_parenthesization
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.66s)
  - S: PASS (0.63s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` is_valid_parenthesization: bug_discriminating
  - `generalize/differential` is_valid_parenthesization: failing
  - `preserve` is_valid_parenthesization: preserved
  - `preserve` is_valid_parenthesization: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` is_valid_parenthesization

> Gợi ý tự động – người review quyết định. Không auto-merge.