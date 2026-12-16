### FixAssist – qb_longest_common_subsequence
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.26s)
  - S: PASS (1.0s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` longest_common_subsequence: bug_discriminating
  - `generalize/differential` Over many inputs (empty, single, repeated chars, mixed), the result must be a su: bug_discriminating
  - `preserve` longest_common_subsequence: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.