### FixAssist – mc_011
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.69s)
  - S: PASS (0.63s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/5 hợp lệ
  - `repro` compute_payout: bug_discriminating
  - `generalize/differential` compute_payout: bug_discriminating
  - `preserve` compute_payout: preserved
  - `caller` compute_payout: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve` compute_payout: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.