### FixAssist – bip_youtube-dl_28
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.16s)
  - S: PASS (0.98s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` _htmlentity_transform: bug_discriminating
  - `generalize/property` _htmlentity_transform: failing
  - `preserve` unescapeHTML: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` _htmlentity_transform

> Gợi ý tự động – người review quyết định. Không auto-merge.