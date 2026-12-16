### FixAssist – bip_youtube-dl_28
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.28s)
  - S: PASS (1.02s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` _htmlentity_transform / unescapeHTML: bug_discriminating
  - `generalize/property` Over many out-of-range numeric entities (decimal and hex, embedded and standalon: failing
  - `preserve` Normal named entities, valid numeric entities (including boundary 0 and 0x10FFFF: preserved
  - `caller` Typical extractor call sites (URLs, titles) keep working with unescapeHTML.: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` Over many out-of-range numeric entities (decimal and hex, embedded and standalon

> Gợi ý tự động – người review quyết định. Không auto-merge.