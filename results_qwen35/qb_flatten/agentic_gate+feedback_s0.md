### FixAssist – qb_flatten
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.64s)
  - S: PASS (0.61s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/4 hợp lệ
  - `repro` flatten: bug_discriminating
  - `generalize/property` flatten: bug_discriminating
  - `preserve` flatten: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve` flatten: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.