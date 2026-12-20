### FixAssist – qb_sqrt
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (60.64s)
  - S: PASS (0.65s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 2/4 hợp lệ
  - `repro` sqrt: bug_discriminating
  - `generalize/differential` sqrt: bug_discriminating
  - `preserve` sqrt: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve` sqrt: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.