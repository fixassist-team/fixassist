### FixAssist – bip_youtube-dl_12
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.59s)
  - S: PASS (1.6s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 5/5 hợp lệ
  - `repro` YoutubeDL._build_format_filter: bug_discriminating
  - `generalize/property` Property: for every string key and every operator, the negated filter 'key!<op>v: bug_discriminating
  - `preserve` YoutubeDL._build_format_filter: preserved
  - `repro` YoutubeDL.build_format_selector (caller of _build_format_filter): bug_discriminating
  - `caller` YoutubeDL.build_format_selector (caller of _build_format_filter): preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.