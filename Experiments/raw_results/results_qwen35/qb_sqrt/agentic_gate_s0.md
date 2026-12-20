### FixAssist – qb_sqrt
- **Cổng 1 (bằng chứng):** `failing` – ❌ chưa đủ
  - B: FAIL (60.62s)
  - S: FAIL (60.67s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/5 hợp lệ
  - `repro` sqrt: failing
  - `generalize/differential` sqrt: failing
  - `preserve` sqrt: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` sqrt: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `generalize/property` sqrt: failing
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 2 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` sqrt
  - `generalize/property` sqrt

> Gợi ý tự động – người review quyết định. Không auto-merge.