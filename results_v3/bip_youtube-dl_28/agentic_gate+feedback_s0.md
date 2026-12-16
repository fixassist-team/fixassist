### FixAssist – bip_youtube-dl_28
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.02s)
  - S: PASS (1.14s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` _htmlentity_transform: bug_discriminating
  - `generalize/property` Property: unescapeHTML never raises on out-of-range numeric entities and keeps t: bug_discriminating
  - `preserve` _htmlentity_transform / unescapeHTML: preserved
  - `caller` unescapeHTML: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.