### FixAssist – qb_rpn_eval
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.68s)
  - S: PASS (0.69s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro/literal` rpn_eval: bug_discriminating
  - `generalize/differential` rpn_eval: bug_discriminating
  - `preserve/literal` rpn_eval: preserved
  - `repro/literal` rpn_eval: bug_discriminating

> Gợi ý tự động – người review quyết định. Không auto-merge.