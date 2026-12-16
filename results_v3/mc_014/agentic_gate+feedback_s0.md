### FixAssist – mc_014
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.98s)
  - S: PASS (0.97s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` mini_claim.report: bug_discriminating
  - `generalize/differential` mini_claim.report.summarize: bug_discriminating
  - `caller` mini_claim.eligibility.compute_payout: preserved
  - `preserve` mini_claim.eligibility.is_facility_excluded: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.