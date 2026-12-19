### FixAssist – qb_find_first_in_sorted
- **Cổng 1 (bằng chứng):** `failing` – ❌ chưa đủ
  - B: FAIL (0.64s)
  - S: FAIL (60.67s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/5 hợp lệ
  - `repro` find_first_in_sorted: failing
  - `generalize/differential` find_first_in_sorted: failing
  - `preserve` find_first_in_sorted: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` find_first_in_sorted: preserved
  - `preserve` find_first_in_sorted: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` find_first_in_sorted

> Gợi ý tự động – người review quyết định. Không auto-merge.