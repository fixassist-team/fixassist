### FixAssist – qb_mergesort
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.71s)
  - S: PASS (0.58s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 2/5 hợp lệ
  - `repro` mergesort: bug_discriminating
  - `generalize/property` mergesort: bug_discriminating
  - `preserve` mergesort: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` mergesort: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` mergesort: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.