### FixAssist – qb_is_valid_parenthesization
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.29s)
  - S: PASS (0.98s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` is_valid_parenthesization: bug_discriminating
  - `generalize/differential` Differential oracle over all strings of parens up to length 7: valid iff depth n: bug_discriminating
  - `preserve` Docstring examples and cases the original code already handles correctly must re: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.