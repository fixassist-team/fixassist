### FixAssist – mc_003
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.64s)
  - S: PASS (0.62s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 5/5 hợp lệ
  - `repro/literal` format_vnd: bug_discriminating
  - `generalize/differential` format_vnd: failing
  - `preserve/literal` format_vnd: preserved
  - `caller/literal` format_vnd: preserved
  - `generalize/property` format_vnd: failing
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 2 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` format_vnd
  - `generalize/property` format_vnd

> Gợi ý tự động – người review quyết định. Không auto-merge.