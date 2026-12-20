### FixAssist – mc_013
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.66s)
  - S: PASS (0.62s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 2/5 hợp lệ
  - `repro` compute_payout: bug_discriminating
  - `generalize/differential` compute_payout: bug_discriminating
  - `preserve` compute_payout: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` summarize: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve` compute_payout: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.