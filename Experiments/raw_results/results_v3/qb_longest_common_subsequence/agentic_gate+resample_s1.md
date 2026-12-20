### FixAssist – qb_longest_common_subsequence
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.11s)
  - S: PASS (1.24s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` longest_common_subsequence: bug_discriminating
  - `generalize/differential` For many inputs, result must be a subsequence of both strings and have the true : bug_discriminating
  - `preserve` longest_common_subsequence: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.