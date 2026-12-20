### FixAssist – mc_005
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.05s)
  - S: PASS (0.92s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` load_policy: bug_discriminating
  - `generalize/property` Property: for any policy dict lacking excluded_services, load_policy must not ra: bug_discriminating
  - `preserve` load_policy: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.