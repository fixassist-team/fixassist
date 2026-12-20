### FixAssist – bip_youtube-dl_15
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.39s)
  - S: PASS (1.23s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` js_to_json: bug_discriminating
  - `generalize/property` Property: for many scientific-notation literals of varied shapes (negative, lead: failing
  - `preserve` js_to_json: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` Property: for many scientific-notation literals of varied shapes (negative, lead

> Gợi ý tự động – người review quyết định. Không auto-merge.