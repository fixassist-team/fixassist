### FixAssist – qb_powerset
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.06s)
  - S: PASS (1.13s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` powerset: bug_discriminating
  - `generalize/property` Property: powerset must return exactly 2^n distinct subsets, each a subset of ar: bug_discriminating
  - `preserve` powerset: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.