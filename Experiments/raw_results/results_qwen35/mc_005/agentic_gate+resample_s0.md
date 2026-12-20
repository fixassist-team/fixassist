### FixAssist – mc_005
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.65s)
  - S: PASS (0.61s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/5 hợp lệ
  - `repro/literal` load_policy: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
  - `repro/literal` load_policy: bug_discriminating
  - `generalize/property` load_policy: bug_discriminating
  - `preserve/literal` load_policy: preserved
  - `caller/literal` load_policy: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.