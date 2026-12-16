### FixAssist – bip_youtube-dl_12
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 2/4 hợp lệ
  - `repro` YoutubeDL._build_format_filter: 
  - `generalize/property` YoutubeDL._build_format_filter: 
  - `preserve` YoutubeDL._build_format_filter: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` YoutubeDL.build_format_selector (caller of _build_format_filter): loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.