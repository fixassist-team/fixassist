### FixAssist – bip_youtube-dl_4
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.87s)
  - S: PASS (0.82s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/5 hợp lệ
  - `repro` JSInterpreter.call_function: bug_discriminating
  - `generalize/literal` JSInterpreter.interpret_expression: failing
  - `preserve` JSInterpreter.interpret_expression: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` JSInterpreter.call_function: preserved
  - `preserve` JSInterpreter.interpret_expression: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/literal` JSInterpreter.interpret_expression

> Gợi ý tự động – người review quyết định. Không auto-merge.