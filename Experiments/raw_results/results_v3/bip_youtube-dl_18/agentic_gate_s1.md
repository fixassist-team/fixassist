### FixAssist – bip_youtube-dl_18
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.56s)
  - S: PASS (1.48s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` YoutubeDL.process_ie_result: bug_discriminating
  - `generalize/property` Property over many inputs: for url_transparent results, the final video's id/ext: bug_discriminating
  - `preserve` YoutubeDL.process_ie_result: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.