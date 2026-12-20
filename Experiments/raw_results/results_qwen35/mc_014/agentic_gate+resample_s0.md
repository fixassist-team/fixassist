### FixAssist – mc_014
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.65s)
  - S: PASS (0.63s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 2/4 hợp lệ
  - `repro` mini_claim.report: bug_discriminating
  - `generalize/property` mini_claim.report.summarize: bug_discriminating
  - `preserve` mini_claim.report.summarize: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` mini_claim.report.excluded: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.