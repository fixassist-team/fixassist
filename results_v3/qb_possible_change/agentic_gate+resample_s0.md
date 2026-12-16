### FixAssist – qb_possible_change
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.98s)
  - S: PASS (1.36s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` possible_change: bug_discriminating
  - `generalize/differential` Differential check against an independent DP reference counting coin-change ways: bug_discriminating
  - `preserve` possible_change: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.