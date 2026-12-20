### FixAssist – bip_youtube-dl_2
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.24s)
  - S: PASS (1.24s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` InfoExtractor._parse_mpd_formats: bug_discriminating
  - `generalize/property` Property: the number of output formats equals the number of (non-DRM) video/audi: bug_discriminating
  - `preserve` InfoExtractor._parse_mpd_formats: preserved
  - `caller` InfoExtractor._parse_mpd_formats: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.