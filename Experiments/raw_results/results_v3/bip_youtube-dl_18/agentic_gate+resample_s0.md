### FixAssist – bip_youtube-dl_18
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.22s)
  - S: PASS (1.25s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` YoutubeDL.process_ie_result: bug_discriminating
  - `generalize/property` Property over many inputs: for url_transparent results, the final id/extractor/e: failing
  - `preserve` YoutubeDL.process_ie_result: preserved
  - `caller` YoutubeDL.process_ie_result: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` Property over many inputs: for url_transparent results, the final id/extractor/e

> Gợi ý tự động – người review quyết định. Không auto-merge.