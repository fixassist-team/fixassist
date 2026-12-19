### FixAssist – qb_gcd
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.65s)
  - S: PASS (0.61s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/5 hợp lệ
  - `repro` gcd: bug_discriminating
  - `generalize/differential` gcd: bug_discriminating
  - `preserve` gcd: preserved
  - `caller` gcd: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `repro` gcd: bug_discriminating

> Gợi ý tự động – người review quyết định. Không auto-merge.