### FixAssist – qb_mergesort
- **Cổng 1 (bằng chứng):** `failing` – ❌ chưa đủ
  - B: FAIL (1.09s)
  - S: FAIL (1.2s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` mergesort: failing
  - `preserve` mergesort: preserved
  - `generalize/differential` mergesort: failing
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` mergesort

> Gợi ý tự động – người review quyết định. Không auto-merge.