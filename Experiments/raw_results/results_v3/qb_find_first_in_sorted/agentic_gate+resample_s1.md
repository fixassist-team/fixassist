### FixAssist – qb_find_first_in_sorted
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.08s)
  - S: PASS (0.97s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` find_first_in_sorted: bug_discriminating
  - `generalize/differential` Differential check against a brute-force reference (lowest index of x, else -1) : bug_discriminating
  - `preserve` find_first_in_sorted: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.