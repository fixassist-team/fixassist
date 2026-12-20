### FixAssist – mc_014
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.14s)
  - S: PASS (1.36s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` mini_claim.report: bug_discriminating
  - `generalize/differential` Differential: over many facility ids (excluded, case/whitespace variants, non-ex: bug_discriminating
  - `preserve` mini_claim.eligibility: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.