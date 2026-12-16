### FixAssist – bip_youtube-dl_28
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.06s)
  - S: PASS (1.06s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` _htmlentity_transform: bug_discriminating
  - `generalize/property` For any numeric entity (decimal or hex) whose codepoint exceeds the valid Unicod: failing
  - `preserve` unescapeHTML: preserved
  - `caller` unescapeHTML: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` For any numeric entity (decimal or hex) whose codepoint exceeds the valid Unicod

> Gợi ý tự động – người review quyết định. Không auto-merge.