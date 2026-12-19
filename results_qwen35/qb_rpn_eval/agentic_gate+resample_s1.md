### FixAssist – qb_rpn_eval
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.63s)
  - S: PASS (0.64s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` rpn_eval: bug_discriminating
  - `generalize/differential` rpn_eval: failing
  - `preserve` rpn_eval: preserved
  - `generalize/differential` rpn_eval: failing
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 2 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` rpn_eval
  - `generalize/differential` rpn_eval

> Gợi ý tự động – người review quyết định. Không auto-merge.