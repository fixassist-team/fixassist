### FixAssist – bip_youtube-dl_5
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.63s)
  - S: PASS (1.12s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` unified_timestamp: bug_discriminating
  - `generalize/differential` unified_timestamp: failing
  - `preserve` unified_timestamp: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` unified_timestamp

> Gợi ý tự động – người review quyết định. Không auto-merge.