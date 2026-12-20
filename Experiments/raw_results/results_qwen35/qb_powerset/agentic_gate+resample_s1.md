### FixAssist – qb_powerset
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.67s)
  - S: PASS (0.59s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/5 hợp lệ
  - `repro` powerset: bug_discriminating
  - `generalize/property` powerset: bug_discriminating
  - `preserve` powerset: preserved
  - `caller` powerset: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve` powerset: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.