### FixAssist – bip_youtube-dl_20
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.42s)
  - S: PASS (1.1s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` get_elements_by_attribute: bug_discriminating
  - `generalize/literal` Same failure mode over many inputs: valueless attributes before or after the tar: bug_discriminating
  - `preserve` get_elements_by_attribute: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.