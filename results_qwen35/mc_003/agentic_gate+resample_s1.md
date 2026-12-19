### FixAssist – mc_003
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.64s)
  - S: PASS (0.65s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` format_vnd: bug_discriminating
  - `generalize/differential` format_vnd: bug_discriminating
  - `preserve` format_vnd: preserved
  - `caller` format_vnd: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.