### FixAssist – qb_shunting_yard
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.01s)
  - S: PASS (0.97s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` shunting_yard: bug_discriminating
  - `generalize/differential` Over many inputs, output must be a permutation of the input tokens and the RPN m: failing
  - `preserve` Operator-free inputs (empty, single number, multiple numbers) already work corre: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` Over many inputs, output must be a permutation of the input tokens and the RPN m

> Gợi ý tự động – người review quyết định. Không auto-merge.