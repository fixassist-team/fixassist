### FixAssist – mc_014
- **Cổng 1 (bằng chứng):** `error` – ❌ chưa đủ
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/9 hợp lệ
  - `repro` summarize: loại – B contract: could not run (rc=2)
  - `generalize/property` summarize: loại – B contract: could not run (rc=2)
  - `preserve` is_facility_excluded: preserved
  - `caller` is_facility_excluded: preserved
  - `preserve` is_facility_excluded: preserved
  - `repro` is_facility_excluded: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
  - `repro` summarize: loại – B contract: could not run (rc=2)
  - `repro` summarize: loại – B contract: could not run (rc=2)
  - `generalize/property` summarize: loại – B contract: could not run (rc=2)

> Gợi ý tự động – người review quyết định. Không auto-merge.