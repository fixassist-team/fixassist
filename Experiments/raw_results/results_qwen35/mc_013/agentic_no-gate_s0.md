### FixAssist – mc_013
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 2/5 hợp lệ
  - `repro` compute_payout: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
  - `generalize/property` compute_payout: 
  - `preserve` compute_payout: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` summarize: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve` compute_payout: 

> Gợi ý tự động – người review quyết định. Không auto-merge.