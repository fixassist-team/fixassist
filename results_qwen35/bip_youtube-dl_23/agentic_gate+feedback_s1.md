### FixAssist – bip_youtube-dl_23
- **Cổng 1 (bằng chứng):** `failing` – ❌ chưa đủ
  - B: FAIL (0.83s)
  - S: FAIL (0.83s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` js_to_json: failing
  - `generalize/property` js_to_json: failing
  - `preserve` js_to_json: preserved
  - `caller` js_to_json: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` js_to_json

> Gợi ý tự động – người review quyết định. Không auto-merge.