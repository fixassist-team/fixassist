### FixAssist – mc_014
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.19s)
  - S: PASS (1.07s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` mini_claim.report.summarize: bug_discriminating
  - `generalize/differential` Differential: over many facilities (excluded, case/whitespace variants, non-excl: bug_discriminating
  - `preserve` mini_claim.eligibility.is_facility_excluded: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.