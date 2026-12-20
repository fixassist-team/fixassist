### FixAssist – bip_youtube-dl_18
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.88s)
  - S: PASS (0.77s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` YoutubeDL.process_ie_result: bug_discriminating
  - `generalize/property` YoutubeDL.process_ie_result: failing
  - `preserve` YoutubeDL.process_ie_result: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` YoutubeDL.process_ie_result

> Gợi ý tự động – người review quyết định. Không auto-merge.