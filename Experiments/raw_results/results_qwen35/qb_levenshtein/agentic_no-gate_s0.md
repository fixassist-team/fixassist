### FixAssist – qb_levenshtein
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 2/4 hợp lệ
  - `repro` levenshtein: 
  - `generalize/differential` levenshtein: 
  - `preserve` levenshtein: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` levenshtein: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.