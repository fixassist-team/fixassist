### FixAssist – qb_bitcount
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (60.6s)
  - S: PASS (0.61s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/5 hợp lệ
  - `repro/literal` bitcount: bug_discriminating
  - `generalize/differential` bitcount: bug_discriminating
  - `preserve/literal` bitcount: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `generalize/property` bitcount: bug_discriminating
  - `generalize/property` bitcount: bug_discriminating

> Gợi ý tự động – người review quyết định. Không auto-merge.