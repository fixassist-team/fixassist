### FixAssist – bip_youtube-dl_20
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.33s)
  - S: PASS (1.39s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` get_elements_by_attribute: bug_discriminating
  - `generalize/literal` Valueless attributes before or after the target attribute must not prevent match: bug_discriminating
  - `preserve` get_elements_by_attribute: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.