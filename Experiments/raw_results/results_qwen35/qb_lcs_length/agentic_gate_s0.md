### FixAssist – qb_lcs_length
- **Cổng 1 (bằng chứng):** `failing` – ❌ chưa đủ
  - B: FAIL (0.64s)
  - S: FAIL (0.64s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/5 hợp lệ
  - `repro` lcs_length: failing
  - `generalize/differential` lcs_length: failing
  - `preserve` lcs_length: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve` lcs_length: preserved
  - `generalize/property` lcs_length: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` lcs_length

> Gợi ý tự động – người review quyết định. Không auto-merge.