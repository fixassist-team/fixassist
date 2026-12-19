### FixAssist – mc_015
- **Cổng 1 (bằng chứng):** `error` – ❌ chưa đủ
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/5 hợp lệ
  - `repro` compute_payout: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
  - `generalize/property` compute_payout: bug_discriminating
  - `preserve` compute_payout: preserved
  - `caller` compute_payout: preserved
  - `preserve/literal` compute_payout: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.