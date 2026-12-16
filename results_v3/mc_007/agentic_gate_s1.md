### FixAssist – mc_007
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.22s)
  - S: PASS (1.11s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/5 hợp lệ
  - `repro` line_total: bug_discriminating
  - `generalize/differential` Property: line_total must equal round_vnd(amount × quantity) over many inputs, b: bug_discriminating
  - `preserve` Existing correct behavior: quantity=1 lines and totals of default-quantity claim: preserved
  - `caller` Callers total_cost and build_report must still work; total_cost must sum quantit: loại – B contract: FAILS on the original code (rc=2), so it is not behavior to preserve
  - `caller` Callers total_cost and summarize must still work; total_cost must sum quantity-a: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.