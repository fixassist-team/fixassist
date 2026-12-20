### FixAssist – qb_next_permutation
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.17s)
  - S: PASS (0.97s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` next_permutation: bug_discriminating
  - `generalize/differential` Differential oracle against sorted list of all permutations: result must be the : bug_discriminating
  - `preserve` next_permutation: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.