### FixAssist – mc_007
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.0s)
  - S: PASS (1.22s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/5 hợp lệ
  - `repro` line_total: bug_discriminating
  - `generalize/differential` line_total must equal round_vnd(amount * quantity) across many amounts/quantitie: bug_discriminating
  - `preserve` Existing correct behavior: default quantity=1 items and empty item lists must ke: preserved
  - `caller` Caller total_cost sums line_total over items; with the fix it must reflect quant: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` Caller total_cost still sums line_total correctly for quantity=1 items (passes b: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.