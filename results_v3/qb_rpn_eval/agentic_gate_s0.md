### FixAssist – qb_rpn_eval
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.94s)
  - S: PASS (1.08s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` rpn_eval: bug_discriminating
  - `generalize/differential` Differential oracle: rpn_eval must match a straightforward independent RPN evalu: failing
  - `preserve` rpn_eval: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` Differential oracle: rpn_eval must match a straightforward independent RPN evalu

> Gợi ý tự động – người review quyết định. Không auto-merge.