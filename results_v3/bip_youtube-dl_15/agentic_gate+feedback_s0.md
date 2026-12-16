### FixAssist – bip_youtube-dl_15
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.3s)
  - S: PASS (1.32s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` js_to_json: bug_discriminating
  - `generalize/property` Property: for many float literals (decimal and scientific notation, positive/neg: bug_discriminating
  - `preserve` js_to_json: preserved
  - `caller` js_to_json: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.