### FixAssist – qb_levenshtein
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.48s)
  - S: PASS (1.33s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` levenshtein: bug_discriminating
  - `generalize/differential` levenshtein: bug_discriminating
  - `preserve` levenshtein: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.