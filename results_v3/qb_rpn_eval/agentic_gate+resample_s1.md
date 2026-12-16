### FixAssist – qb_rpn_eval
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.02s)
  - S: PASS (1.08s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` rpn_eval: bug_discriminating
  - `generalize/differential` Differential oracle: rpn_eval must match an independent standard RPN evaluator (: bug_discriminating
  - `preserve` Correct behavior that must not change: commutative ops, single-value stack, nega: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.