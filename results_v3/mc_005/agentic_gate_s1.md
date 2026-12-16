### FixAssist – mc_005
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.93s)
  - S: PASS (1.31s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` load_policy: bug_discriminating
  - `generalize/property` For any policy dict lacking excluded_services, load_policy must succeed and yiel: bug_discriminating
  - `preserve` load_policy: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.