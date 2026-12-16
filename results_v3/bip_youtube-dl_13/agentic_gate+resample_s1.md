### FixAssist – bip_youtube-dl_13
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.91s)
  - S: PASS (1.19s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` urljoin: bug_discriminating
  - `generalize/property` Property: whenever `path` is an absolute URL with a valid URI scheme (any scheme: bug_discriminating
  - `preserve` urljoin: regressed
  - `caller` urljoin (caller: InfoExtractor._parse_html5_media_entries): preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.