### FixAssist – qb_lcs_length
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 2/5 hợp lệ
  - `repro` lcs_length: 
  - `generalize/differential` lcs_length: 
  - `preserve` lcs_length: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` lcs_length: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve` lcs_length: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.