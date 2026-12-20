### FixAssist – qb_longest_common_subsequence
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.65s)
  - S: PASS (0.63s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 5/5 hợp lệ
  - `repro` longest_common_subsequence: bug_discriminating
  - `generalize/property` longest_common_subsequence: bug_discriminating
  - `preserve` longest_common_subsequence: preserved
  - `caller` longest_common_subsequence: preserved
  - `generalize/differential` longest_common_subsequence: bug_discriminating

> Gợi ý tự động – người review quyết định. Không auto-merge.