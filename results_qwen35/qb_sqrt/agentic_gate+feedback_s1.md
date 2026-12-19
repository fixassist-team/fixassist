### FixAssist – qb_sqrt
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` sqrt: failing
  - `generalize/differential` sqrt: failing
  - `preserve` sqrt: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` sqrt

> Gợi ý tự động – người review quyết định. Không auto-merge.