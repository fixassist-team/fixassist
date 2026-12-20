### FixAssist – qb_pascal
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.74s)
  - S: PASS (0.62s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/5 hợp lệ
  - `repro` pascal: bug_discriminating
  - `generalize/differential` pascal: bug_discriminating
  - `preserve` pascal: preserved
  - `generalize/property` pascal: bug_discriminating
  - `caller` pascal: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.