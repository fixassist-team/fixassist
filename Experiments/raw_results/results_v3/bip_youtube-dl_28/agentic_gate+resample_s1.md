### FixAssist – bip_youtube-dl_28
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.15s)
  - S: PASS (1.23s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` unescapeHTML / _htmlentity_transform: bug_discriminating
  - `generalize/property` Property: entities with valid codepoints are unescaped to that char; out-of-rang: failing
  - `preserve` unescapeHTML / _htmlentity_transform: preserved
  - `caller` unescapeHTML: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` Property: entities with valid codepoints are unescaped to that char; out-of-rang

> Gợi ý tự động – người review quyết định. Không auto-merge.