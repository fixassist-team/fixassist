### FixAssist – qb_bucketsort
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.59s)
  - S: PASS (0.61s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/4 hợp lệ
  - `repro` bucketsort: bug_discriminating
  - `generalize/property` bucketsort: failing
  - `preserve` bucketsort: preserved
  - `caller` bucketsort: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` bucketsort

> Gợi ý tự động – người review quyết định. Không auto-merge.