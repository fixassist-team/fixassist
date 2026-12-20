### FixAssist – qb_wrap
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.65s)
  - S: PASS (0.62s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 2/4 hợp lệ
  - `repro` wrap: bug_discriminating
  - `generalize/property` wrap: bug_discriminating
  - `preserve` wrap: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve` wrap: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.