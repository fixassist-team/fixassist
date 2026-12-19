### FixAssist – qb_find_in_sorted
- **Cổng 1 (bằng chứng):** `failing` – ❌ chưa đủ
  - B: FAIL (0.66s)
  - S: FAIL (0.66s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/5 hợp lệ
  - `repro` find_in_sorted: failing
  - `generalize/property` find_in_sorted: failing
  - `preserve` find_in_sorted: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve` find_in_sorted: preserved
  - `caller` find_in_sorted: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` find_in_sorted

> Gợi ý tự động – người review quyết định. Không auto-merge.