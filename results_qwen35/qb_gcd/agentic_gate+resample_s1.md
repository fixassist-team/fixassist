### FixAssist – qb_gcd
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.65s)
  - S: PASS (0.56s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 5/5 hợp lệ
  - `repro` gcd: bug_discriminating
  - `generalize/property` gcd: bug_discriminating
  - `caller` gcd: preserved
  - `preserve` gcd: preserved
  - `generalize/property` gcd: bug_discriminating

> Gợi ý tự động – người review quyết định. Không auto-merge.