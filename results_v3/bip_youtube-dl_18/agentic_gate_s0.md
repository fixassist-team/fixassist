### FixAssist – bip_youtube-dl_18
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.32s)
  - S: PASS (1.3s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` YoutubeDL.process_ie_result: bug_discriminating
  - `generalize/property` Property over 6 distinct outer/inner extractor pairs (including empty ids, dupli: failing
  - `preserve` YoutubeDL.process_ie_result: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` Property over 6 distinct outer/inner extractor pairs (including empty ids, dupli

> Gợi ý tự động – người review quyết định. Không auto-merge.