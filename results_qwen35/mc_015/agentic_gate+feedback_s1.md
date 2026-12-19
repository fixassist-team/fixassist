### FixAssist – mc_015
- **Cổng 1 (bằng chứng):** `error` – ❌ chưa đủ
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 6/9 hợp lệ
  - `repro` line_total: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
  - `generalize/differential` line_total: bug_discriminating
  - `preserve` line_total: preserved
  - `caller` total_cost: preserved
  - `repro` line_total: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
  - `repro` line_total: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
  - `generalize/differential` line_total: bug_discriminating
  - `preserve` line_total: preserved
  - `caller` total_cost: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.