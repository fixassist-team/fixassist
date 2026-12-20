### FixAssist – mc_014
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.05s)
  - S: PASS (1.26s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` mini_claim.report.summarize: bug_discriminating
  - `generalize/differential` Differential check: for many facility ids (excluded, case/whitespace variants, n: bug_discriminating
  - `preserve` Preserve: the underlying eligibility functions (is_facility_excluded, compute_pa: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.