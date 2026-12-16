### FixAssist – mc_005
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/5 hợp lệ
  - `repro` load_policy: 
  - `generalize/property` load_policy: 
  - `preserve` load_policy: loại – lint: calling __import__ is not allowed
  - `preserve` load_policy: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve` load_policy: 

> Gợi ý tự động – người review quyết định. Không auto-merge.