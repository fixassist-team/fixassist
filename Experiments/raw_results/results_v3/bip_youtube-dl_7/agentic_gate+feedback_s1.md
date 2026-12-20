### FixAssist – bip_youtube-dl_7
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.23s)
  - S: PASS (0.99s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` js_to_json: bug_discriminating
  - `generalize/differential` js_to_json: bug_discriminating
  - `preserve` js_to_json: preserved
  - `caller` js_to_json: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.