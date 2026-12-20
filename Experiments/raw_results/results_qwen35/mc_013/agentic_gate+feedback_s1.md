### FixAssist – mc_013
- **Cổng 1 (bằng chứng):** `error` – ❌ chưa đủ
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 6/15 hợp lệ
  - `repro` compute_payout: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
  - `generalize/property` compute_payout: bug_discriminating
  - `preserve` compute_payout: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` summarize: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve` compute_payout: preserved
  - `repro` compute_payout: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
  - `generalize/property` compute_payout: bug_discriminating
  - `preserve` compute_payout: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` summarize: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve` compute_payout: preserved
  - `repro` compute_payout: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
  - `generalize/property` compute_payout: bug_discriminating
  - `preserve` compute_payout: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` summarize: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve` compute_payout: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.