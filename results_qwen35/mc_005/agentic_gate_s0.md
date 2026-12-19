### FixAssist – mc_005
- **Cổng 1 (bằng chứng):** `error` – ❌ chưa đủ
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/5 hợp lệ
  - `repro` load_policy: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
  - `generalize/property` load_policy: bug_discriminating
  - `preserve` load_policy: preserved
  - `caller` load_policy: preserved
  - `repro` load_policy: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug

> Gợi ý tự động – người review quyết định. Không auto-merge.