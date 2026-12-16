### FixAssist – qb_bitcount
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (61.14s)
  - S: PASS (1.06s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/4 hợp lệ
  - `repro` bitcount: bug_discriminating
  - `generalize/differential` bitcount: bug_discriminating
  - `preserve` bitcount: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve` bitcount: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.