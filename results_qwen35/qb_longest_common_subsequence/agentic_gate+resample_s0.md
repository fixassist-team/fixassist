### FixAssist – qb_longest_common_subsequence
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.69s)
  - S: PASS (0.57s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/5 hợp lệ
  - `repro` longest_common_subsequence: bug_discriminating
  - `generalize/differential` longest_common_subsequence: failing
  - `preserve` longest_common_subsequence: preserved
  - `caller` longest_common_subsequence: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` longest_common_subsequence: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` longest_common_subsequence

> Gợi ý tự động – người review quyết định. Không auto-merge.