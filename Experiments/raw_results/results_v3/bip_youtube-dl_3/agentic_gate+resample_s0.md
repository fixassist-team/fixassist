### FixAssist – bip_youtube-dl_3
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.64s)
  - S: PASS (2.01s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` unescapeHTML: bug_discriminating
  - `generalize/differential` Differential: for '&' + char + entity, the leading '&' and char must be preserve: bug_discriminating
  - `preserve` unescapeHTML: preserved
  - `caller` unescapeHTML: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.