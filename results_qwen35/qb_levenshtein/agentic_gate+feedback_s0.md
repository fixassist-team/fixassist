### FixAssist – qb_levenshtein
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.65s)
  - S: PASS (0.63s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 5/5 hợp lệ
  - `repro` levenshtein: bug_discriminating
  - `generalize/differential` levenshtein: bug_discriminating
  - `preserve` levenshtein: preserved
  - `caller` levenshtein: preserved
  - `preserve` levenshtein: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.