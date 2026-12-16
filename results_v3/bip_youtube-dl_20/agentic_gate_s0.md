### FixAssist – bip_youtube-dl_20
- **Cổng 1 (bằng chứng):** `failing` – ❌ chưa đủ
  - B: FAIL (1.32s)
  - S: FAIL (1.17s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` get_elements_by_attribute: failing
  - `generalize/literal` get_elements_by_attribute: failing
  - `preserve` get_elements_by_attribute: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/literal` get_elements_by_attribute

> Gợi ý tự động – người review quyết định. Không auto-merge.