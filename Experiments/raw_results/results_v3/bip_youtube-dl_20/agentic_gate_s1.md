### FixAssist – bip_youtube-dl_20
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.21s)
  - S: PASS (1.18s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` get_elements_by_attribute: bug_discriminating
  - `generalize/literal` get_elements_by_attribute: failing
  - `preserve` get_elements_by_attribute: preserved
  - `caller` get_element_by_class: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/literal` get_elements_by_attribute

> Gợi ý tự động – người review quyết định. Không auto-merge.