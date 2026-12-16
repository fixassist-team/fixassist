### FixAssist – mc_003
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.93s)
  - S: PASS (1.09s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` format_vnd: bug_discriminating
  - `generalize/differential` Differential oracle: format_vnd must equal an independent grouping reference ove: bug_discriminating
  - `preserve` format_vnd: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.