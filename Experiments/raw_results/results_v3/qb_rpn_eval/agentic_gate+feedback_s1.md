### FixAssist – qb_rpn_eval
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.19s)
  - S: PASS (1.11s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` rpn_eval: bug_discriminating
  - `generalize/differential` Differential oracle: rpn_eval must match an independent RPN evaluator over many : bug_discriminating
  - `preserve` rpn_eval: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.