### FixAssist – qb_gcd
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 1/4 hợp lệ
  - `repro` gcd: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
  - `generalize/differential` gcd: 
  - `preserve` gcd: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` gcd: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.