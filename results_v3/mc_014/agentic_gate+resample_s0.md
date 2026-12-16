### FixAssist – mc_014
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.26s)
  - S: PASS (0.92s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` mini_claim.report.summarize: bug_discriminating
  - `generalize/differential` Differential check: over many facility ids (excluded, case/whitespace variants, : bug_discriminating
  - `preserve` The patch only fixes the import name in report.py; eligibility behavior (facilit: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.