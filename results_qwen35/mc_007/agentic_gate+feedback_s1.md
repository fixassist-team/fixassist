### FixAssist – mc_007
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 5/5 hợp lệ
  - `repro` line_total: bug_discriminating
  - `generalize/differential` line_total: failing
  - `preserve` line_total: preserved
  - `caller` line_total: preserved
  - `preserve` total_cost: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` line_total

> Gợi ý tự động – người review quyết định. Không auto-merge.