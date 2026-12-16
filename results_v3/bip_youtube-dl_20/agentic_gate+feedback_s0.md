### FixAssist – bip_youtube-dl_20
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.35s)
  - S: PASS (1.15s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` get_elements_by_attribute: bug_discriminating
  - `generalize/property` get_elements_by_attribute: bug_discriminating
  - `preserve` get_elements_by_attribute: preserved
  - `caller` get_elements_by_class: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.