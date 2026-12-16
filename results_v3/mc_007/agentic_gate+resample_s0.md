### FixAssist – mc_007
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.19s)
  - S: PASS (1.02s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/5 hợp lệ
  - `repro` line_total: bug_discriminating
  - `generalize/differential` Differential oracle: line_total must equal round_vnd(amount * quantity) over man: bug_discriminating
  - `preserve` Existing correct behavior: quantity=1 lines and empty totals must be unchanged b: preserved
  - `caller` Callers of line_total (total_cost, report.build_report) still work; quantity-1 s: loại – B contract: FAILS on the original code (rc=2), so it is not behavior to preserve
  - `caller` Callers of line_total (total_cost, report.summarize) still work correctly with t: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.