### FixAssist – mc_014
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 2/4 hợp lệ
  - `repro` mini_claim.report.summarize: 
  - `generalize/differential` Differential oracle: for many facility ids (case/whitespace variants, excluded a: loại – B contract: could not run (rc=2)
  - `caller` mini_claim.eligibility.is_facility_excluded: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` mini_claim.eligibility.is_facility_excluded: 

> Gợi ý tự động – người review quyết định. Không auto-merge.