### FixAssist – qb_possible_change
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.12s)
  - S: PASS (1.04s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` possible_change: bug_discriminating
  - `generalize/differential` Differential oracle against an independent DP reference over many inputs includi: bug_discriminating
  - `preserve` possible_change: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.