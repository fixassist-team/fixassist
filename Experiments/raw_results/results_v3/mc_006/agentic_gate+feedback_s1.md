### FixAssist – mc_006
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.02s)
  - S: PASS (1.25s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` Policy.is_service_excluded: bug_discriminating
  - `generalize/differential` Differential oracle: exclusion must match after the documented normalization (ca: bug_discriminating
  - `preserve` Policy.is_service_excluded: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.