### FixAssist – qb_max_sublist_sum
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.19s)
  - S: PASS (0.89s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 5/5 hợp lệ
  - `repro` max_sublist_sum: bug_discriminating
  - `generalize/differential` max_sublist_sum: failing
  - `preserve` max_sublist_sum: preserved
  - `preserve` max_sublist_sum: regressed
  - `repro` max_sublist_sum: bug_discriminating
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` max_sublist_sum

> Gợi ý tự động – người review quyết định. Không auto-merge.