### FixAssist – mc_004
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/5 hợp lệ
  - `repro` is_within_coverage: 
  - `generalize/property` is_within_coverage: 
  - `preserve` is_within_coverage: 
  - `caller` Policy.covers: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` Policy.covers: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.