### FixAssist – bip_youtube-dl_3
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.29s)
  - S: PASS (1.18s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` unescapeHTML: bug_discriminating
  - `generalize/property` Property over many inputs: a literal '&' followed by non-entity text before a va: bug_discriminating
  - `preserve` unescapeHTML: preserved
  - `caller` unescapeHTML: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.