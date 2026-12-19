### FixAssist – mc_014
- **Cổng 1 (bằng chứng):** `error` – ❌ chưa đủ
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 2/9 hợp lệ
  - `repro` summarize: loại – B contract: could not run (rc=2)
  - `generalize/property` summarize: loại – B contract: could not run (rc=2)
  - `preserve` summarize: loại – B contract: FAILS on the original code (rc=2), so it is not behavior to preserve
  - `caller` summarize: loại – B contract: FAILS on the original code (rc=2), so it is not behavior to preserve
  - `repro` summarize: loại – B contract: could not run (rc=2)
  - `repro` summarize: loại – B contract: could not run (rc=2)
  - `generalize/property` summarize: loại – B contract: could not run (rc=2)
  - `preserve` is_facility_excluded: preserved
  - `caller` is_facility_excluded: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.