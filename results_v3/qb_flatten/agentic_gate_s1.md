### FixAssist – qb_flatten
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.14s)
  - S: PASS (1.16s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` flatten: bug_discriminating
  - `generalize/differential` Differential oracle: flatten must equal an independent recursive reference over : bug_discriminating
  - `preserve` flatten: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.