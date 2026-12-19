### FixAssist – bip_youtube-dl_3
- **Cổng 1 (bằng chứng):** `failing` – ❌ chưa đủ
  - B: FAIL (0.83s)
  - S: FAIL (0.9s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` unescapeHTML: failing
  - `generalize/differential` unescapeHTML: failing
  - `preserve` unescapeHTML: preserved
  - `caller` unescapeHTML: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` unescapeHTML

> Gợi ý tự động – người review quyết định. Không auto-merge.