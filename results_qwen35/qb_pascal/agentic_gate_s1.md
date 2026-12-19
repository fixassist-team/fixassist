### FixAssist – qb_pascal
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.61s)
  - S: PASS (0.66s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 2/5 hợp lệ
  - `repro` pascal: bug_discriminating
  - `generalize/property` pascal: bug_discriminating
  - `preserve` pascal: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` pascal: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve` pascal: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.