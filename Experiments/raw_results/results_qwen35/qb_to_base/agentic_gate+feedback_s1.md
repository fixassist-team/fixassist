### FixAssist – qb_to_base
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.68s)
  - S: PASS (0.61s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 5/5 hợp lệ
  - `repro` to_base: bug_discriminating
  - `generalize/differential` to_base: bug_discriminating
  - `preserve` to_base: preserved
  - `generalize/property` to_base: bug_discriminating
  - `generalize/property` to_base: bug_discriminating

> Gợi ý tự động – người review quyết định. Không auto-merge.