### FixAssist – qb_kheapsort
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.1s)
  - S: PASS (0.91s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` kheapsort: bug_discriminating
  - `generalize/property` Over many k-displaced inputs (including empty, single, negatives, duplicates-fre: failing
  - `preserve` kheapsort: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` Over many k-displaced inputs (including empty, single, negatives, duplicates-fre

> Gợi ý tự động – người review quyết định. Không auto-merge.