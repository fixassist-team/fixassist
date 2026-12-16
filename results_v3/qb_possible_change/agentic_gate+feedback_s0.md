### FixAssist – qb_possible_change
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.35s)
  - S: PASS (1.15s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 2/3 hợp lệ
  - `repro` possible_change: bug_discriminating
  - `generalize/differential` possible_change: bug_discriminating
  - `preserve` possible_change: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.