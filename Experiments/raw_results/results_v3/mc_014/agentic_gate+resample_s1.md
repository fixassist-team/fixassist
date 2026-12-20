### FixAssist – mc_014
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.34s)
  - S: PASS (1.92s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 2/3 hợp lệ
  - `repro` mini_claim.report.summarize: bug_discriminating
  - `generalize/differential` Differential check: for many facility ids (case/whitespace variants, excluded an: bug_discriminating
  - `preserve` mini_claim.eligibility.is_facility_excluded: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.