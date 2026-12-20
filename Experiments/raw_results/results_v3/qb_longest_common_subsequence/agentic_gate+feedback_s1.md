### FixAssist – qb_longest_common_subsequence
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.06s)
  - S: PASS (0.94s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` longest_common_subsequence: bug_discriminating
  - `generalize/differential` Property: result is a common subsequence of both inputs and its length equals th: bug_discriminating
  - `preserve` Existing correct behavior on empty inputs, identical strings, disjoint strings, : preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.