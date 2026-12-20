### FixAssist – mc_004
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.59s)
  - S: PASS (0.61s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/5 hợp lệ
  - `repro` is_within_coverage: bug_discriminating
  - `generalize/property` is_within_coverage: bug_discriminating
  - `preserve` is_within_coverage: preserved
  - `caller` Policy.covers: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` Policy.covers: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.