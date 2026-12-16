### FixAssist – qb_flatten
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.01s)
  - S: PASS (1.42s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` flatten: bug_discriminating
  - `generalize/differential` Differential oracle: flatten must equal a straightforward recursive reference ov: bug_discriminating
  - `preserve` flatten: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.