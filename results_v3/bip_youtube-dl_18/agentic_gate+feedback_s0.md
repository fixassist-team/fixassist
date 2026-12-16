### FixAssist – bip_youtube-dl_18
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.23s)
  - S: PASS (1.16s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` YoutubeDL.process_ie_result: bug_discriminating
  - `generalize/property` Property over many outer/inner value combinations: for url_transparent results, : bug_discriminating
  - `preserve` YoutubeDL.process_ie_result: preserved
  - `caller` YoutubeDL.process_ie_result: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.