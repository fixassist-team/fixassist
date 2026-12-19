### FixAssist – qb_rpn_eval
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.68s)
  - S: PASS (0.6s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` rpn_eval: bug_discriminating
  - `generalize/differential` rpn_eval: failing
  - `preserve` rpn_eval: preserved
  - `caller` rpn_eval: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` rpn_eval

> Gợi ý tự động – người review quyết định. Không auto-merge.