### FixAssist – mc_001
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.27s)
  - S: PASS (1.03s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` parse_amount: bug_discriminating
  - `generalize/differential` parse_amount: failing
  - `preserve` parse_amount: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` parse_amount

> Gợi ý tự động – người review quyết định. Không auto-merge.