### FixAssist – bip_youtube-dl_2
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.32s)
  - S: PASS (1.53s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 5/5 hợp lệ
  - `repro` InfoExtractor._parse_mpd_formats: bug_discriminating
  - `generalize/property` Property over many inputs (unique and duplicated representation ids, varying cou: failing
  - `generalize/property` Property over many inputs (unique and duplicated representation ids, varying cou: failing
  - `preserve` InfoExtractor._parse_mpd_formats: preserved
  - `caller` InfoExtractor._parse_mpd_formats: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 2 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` Property over many inputs (unique and duplicated representation ids, varying cou
  - `generalize/property` Property over many inputs (unique and duplicated representation ids, varying cou

> Gợi ý tự động – người review quyết định. Không auto-merge.