### FixAssist – qb_powerset
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.2s)
  - S: PASS (1.17s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` powerset: bug_discriminating
  - `generalize/property` Property check over many inputs: output must have 2^n distinct subsets, all subs: bug_discriminating
  - `preserve` powerset: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.