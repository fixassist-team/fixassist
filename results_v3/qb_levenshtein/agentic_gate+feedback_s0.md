### FixAssist – qb_levenshtein
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.54s)
  - S: PASS (1.25s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` levenshtein: bug_discriminating
  - `generalize/differential` Differential check against an independent DP reference over many random and boun: bug_discriminating
  - `preserve` levenshtein: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.