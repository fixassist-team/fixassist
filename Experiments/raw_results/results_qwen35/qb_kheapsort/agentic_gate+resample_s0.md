### FixAssist – qb_kheapsort
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.64s)
  - S: PASS (0.62s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 2/4 hợp lệ
  - `repro` kheapsort: bug_discriminating
  - `generalize/differential` kheapsort: bug_discriminating
  - `preserve` kheapsort: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` kheapsort: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.