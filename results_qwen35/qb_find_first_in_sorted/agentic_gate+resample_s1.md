### FixAssist – qb_find_first_in_sorted
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (60.63s)
  - S: PASS (0.63s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 1/2 hợp lệ
  - `repro` find_first_in_sorted: bug_discriminating
  - `generalize/differential` find_first_in_sorted: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug

> Gợi ý tự động – người review quyết định. Không auto-merge.