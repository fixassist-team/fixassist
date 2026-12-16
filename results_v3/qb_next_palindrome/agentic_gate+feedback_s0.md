### FixAssist – qb_next_palindrome
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` next_palindrome: failing
  - `generalize/differential` Differential oracle: brute-force search for the next palindromic integer over ma: failing
  - `preserve` next_palindrome: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` Differential oracle: brute-force search for the next palindromic integer over ma

> Gợi ý tự động – người review quyết định. Không auto-merge.