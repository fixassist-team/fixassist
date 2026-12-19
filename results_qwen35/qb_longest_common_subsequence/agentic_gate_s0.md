### FixAssist – qb_longest_common_subsequence
- **Cổng 1 (bằng chứng):** `failing` – ❌ chưa đủ
  - B: FAIL (0.67s)
  - S: FAIL (0.65s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` longest_common_subsequence: failing
  - `generalize/differential` longest_common_subsequence: failing
  - `preserve` longest_common_subsequence: preserved
  - `preserve` longest_common_subsequence: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` longest_common_subsequence

> Gợi ý tự động – người review quyết định. Không auto-merge.