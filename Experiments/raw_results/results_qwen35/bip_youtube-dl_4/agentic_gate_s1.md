### FixAssist – bip_youtube-dl_4
- **Cổng 1 (bằng chứng):** `failing` – ❌ chưa đủ
  - B: FAIL (0.86s)
  - S: FAIL (0.86s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 2/2 hợp lệ
  - `repro` JSInterpreter.call_function: failing
  - `generalize/property` JSInterpreter.call_function: failing
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` JSInterpreter.call_function

> Gợi ý tự động – người review quyết định. Không auto-merge.