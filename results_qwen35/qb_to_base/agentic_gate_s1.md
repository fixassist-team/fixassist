### FixAssist – qb_to_base
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.6s)
  - S: PASS (0.57s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/5 hợp lệ
  - `repro/literal` to_base: bug_discriminating
  - `generalize/differential` to_base: bug_discriminating
  - `preserve/literal` to_base: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `generalize/property` to_base: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
  - `repro/literal` to_base: bug_discriminating

> Gợi ý tự động – người review quyết định. Không auto-merge.