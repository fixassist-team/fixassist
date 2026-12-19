### FixAssist – qb_subsequences
- **Cổng 1 (bằng chứng):** `failing` – ❌ chưa đủ
  - B: FAIL (0.63s)
  - S: FAIL (0.69s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` subsequences: failing
  - `generalize/differential` subsequences: failing
  - `preserve` subsequences: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` subsequences

> Gợi ý tự động – người review quyết định. Không auto-merge.