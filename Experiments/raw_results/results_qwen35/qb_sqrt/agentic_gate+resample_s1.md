### FixAssist – qb_sqrt
- **Cổng 1 (bằng chứng):** `failing` – ❌ chưa đủ
  - B: FAIL (60.75s)
  - S: FAIL (60.65s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 2/3 hợp lệ
  - `repro` sqrt: failing
  - `generalize/differential` sqrt: failing
  - `preserve` sqrt: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` sqrt

> Gợi ý tự động – người review quyết định. Không auto-merge.