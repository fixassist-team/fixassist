### FixAssist – bip_youtube-dl_3
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.5s)
  - S: PASS (1.19s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` unescapeHTML: bug_discriminating
  - `generalize/property` Property: a literal '&' followed by any non-entity-name character is preserved a: bug_discriminating
  - `preserve` unescapeHTML: preserved
  - `caller` unescapeHTML: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.