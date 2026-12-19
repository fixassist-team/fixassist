### FixAssist – qb_max_sublist_sum
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.64s)
  - S: PASS (0.62s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` max_sublist_sum: bug_discriminating
  - `generalize/differential` max_sublist_sum: failing
  - `repro` max_sublist_sum: bug_discriminating
  - `generalize/literal` max_sublist_sum: failing
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 2 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` max_sublist_sum
  - `generalize/literal` max_sublist_sum

> Gợi ý tự động – người review quyết định. Không auto-merge.