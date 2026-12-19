### FixAssist – qb_find_first_in_sorted
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.65s)
  - S: PASS (0.62s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` find_first_in_sorted: bug_discriminating
  - `generalize/differential` find_first_in_sorted: failing
  - `preserve` find_first_in_sorted: preserved
  - `preserve` find_first_in_sorted: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` find_first_in_sorted

> Gợi ý tự động – người review quyết định. Không auto-merge.