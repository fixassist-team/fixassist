### FixAssist – mc_006
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.59s)
  - S: PASS (0.61s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/5 hợp lệ
  - `repro` Policy.is_service_excluded: bug_discriminating
  - `generalize/property` Policy.is_service_excluded: bug_discriminating
  - `preserve` Policy.is_service_excluded: preserved
  - `caller` Policy.is_service_excluded: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve` Policy.is_service_excluded: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.