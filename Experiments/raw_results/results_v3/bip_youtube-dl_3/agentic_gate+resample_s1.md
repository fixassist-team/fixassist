### FixAssist – bip_youtube-dl_3
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.26s)
  - S: PASS (1.26s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` unescapeHTML: bug_discriminating
  - `generalize/differential` Differential vs html.unescape over many '&' + char + entity inputs: the stray '&: bug_discriminating
  - `preserve` unescapeHTML: preserved
  - `caller` unescapeHTML: regressed

> Gợi ý tự động – người review quyết định. Không auto-merge.