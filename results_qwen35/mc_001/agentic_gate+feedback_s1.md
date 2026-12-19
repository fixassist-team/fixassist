### FixAssist – mc_001
- **Cổng 1 (bằng chứng):** `failing` – ❌ chưa đủ
  - B: FAIL (0.59s)
  - S: FAIL (0.64s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 2/2 hợp lệ
  - `repro` parse_amount: failing
  - `generalize/differential` parse_amount: failing
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` parse_amount

> Gợi ý tự động – người review quyết định. Không auto-merge.