### FixAssist – qb_possible_change
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 2/3 hợp lệ
  - `repro` possible_change: failing
  - `generalize/differential` possible_change: failing
  - `preserve` possible_change: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` possible_change

> Gợi ý tự động – người review quyết định. Không auto-merge.