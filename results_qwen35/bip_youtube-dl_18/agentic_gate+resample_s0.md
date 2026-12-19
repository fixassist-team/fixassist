### FixAssist – bip_youtube-dl_18
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.01s)
  - S: PASS (1.02s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 5/5 hợp lệ
  - `repro/literal` YoutubeDL.process_ie_result: bug_discriminating
  - `generalize/property` YoutubeDL.process_ie_result: failing
  - `preserve/literal` YoutubeDL.process_ie_result: preserved
  - `caller/literal` YoutubeDL.process_ie_result: preserved
  - `preserve/literal` YoutubeDL.process_ie_result: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` YoutubeDL.process_ie_result

> Gợi ý tự động – người review quyết định. Không auto-merge.