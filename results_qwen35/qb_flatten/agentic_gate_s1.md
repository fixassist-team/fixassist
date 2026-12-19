### FixAssist – qb_flatten
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.64s)
  - S: PASS (0.62s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` flatten: bug_discriminating
  - `generalize/property` flatten: bug_discriminating
  - `caller` flatten: preserved
  - `generalize/differential` flatten: bug_discriminating

> Gợi ý tự động – người review quyết định. Không auto-merge.