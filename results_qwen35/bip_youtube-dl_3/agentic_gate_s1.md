### FixAssist – bip_youtube-dl_3
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.88s)
  - S: PASS (0.84s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` unescapeHTML: bug_discriminating
  - `generalize/differential` unescapeHTML: failing
  - `preserve` unescapeHTML: regressed
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` unescapeHTML

> Gợi ý tự động – người review quyết định. Không auto-merge.