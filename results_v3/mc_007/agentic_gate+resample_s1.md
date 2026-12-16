### FixAssist – mc_007
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.98s)
  - S: PASS (1.23s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` line_total: bug_discriminating
  - `generalize/differential` Differential oracle: line_total must equal round_vnd(amount × quantity) over man: bug_discriminating
  - `preserve` line_total: preserved
  - `caller` total_cost: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.