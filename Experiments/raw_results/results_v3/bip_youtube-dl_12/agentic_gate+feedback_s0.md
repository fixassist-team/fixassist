### FixAssist – bip_youtube-dl_12
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.5s)
  - S: PASS (1.31s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` YoutubeDL._build_format_filter: bug_discriminating
  - `generalize/differential` YoutubeDL._build_format_filter: bug_discriminating
  - `preserve` YoutubeDL._build_format_filter: preserved
  - `caller` YoutubeDL.build_format_selector (caller of _build_format_filter): preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.