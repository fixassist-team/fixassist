### FixAssist – qb_kth
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.66s)
  - S: PASS (0.62s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/4 hợp lệ
  - `repro` kth: bug_discriminating
  - `generalize/differential` kth: bug_discriminating
  - `preserve` kth: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` kth: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.