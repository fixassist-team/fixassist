### FixAssist – mc_005
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.64s)
  - S: PASS (0.58s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 7/8 hợp lệ
  - `repro` load_policy: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
  - `generalize/property` load_policy: bug_discriminating
  - `preserve` load_policy: preserved
  - `caller` load_policy: preserved
  - `repro` load_policy: bug_discriminating
  - `generalize/property` load_policy: bug_discriminating
  - `preserve` load_policy: preserved
  - `caller` load_policy: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.