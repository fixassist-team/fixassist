### FixAssist – bip_youtube-dl_28
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.16s)
  - S: PASS (1.08s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` _htmlentity_transform: bug_discriminating
  - `generalize/differential` Differential oracle: numeric entities within chr range decode to the character; : bug_discriminating
  - `preserve` unescapeHTML: preserved
  - `caller` unescapeHTML: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.