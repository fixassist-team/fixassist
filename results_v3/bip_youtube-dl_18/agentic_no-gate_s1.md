### FixAssist – bip_youtube-dl_18
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/5 hợp lệ
  - `repro` YoutubeDL.process_ie_result: 
  - `generalize/property` YoutubeDL.process_ie_result: 
  - `preserve` YoutubeDL.process_ie_result: 
  - `caller` YoutubeDL.process_ie_result (via extract_info callers): loại – lint: no assert or pytest.raises
  - `caller` YoutubeDL.process_ie_result (via extract_info callers): loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.