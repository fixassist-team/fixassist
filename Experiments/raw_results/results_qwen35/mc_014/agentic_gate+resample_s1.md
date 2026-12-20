### FixAssist – mc_014
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.75s)
  - S: PASS (0.63s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/5 hợp lệ
  - `repro` mini_claim.report.summarize: bug_discriminating
  - `generalize/property` mini_claim.report.summarize: failing
  - `preserve` mini_claim.eligibility.is_facility_excluded: preserved
  - `caller/property` mini_claim.report.summarize: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller/property` mini_claim.report.summarize: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` mini_claim.report.summarize

> Gợi ý tự động – người review quyết định. Không auto-merge.