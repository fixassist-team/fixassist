### FixAssist – mc_010
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.09s)
  - S: PASS (1.02s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` compute_payout: bug_discriminating
  - `generalize/property` Property over many inputs: payout is capped by remaining annual limit (limit - u: bug_discriminating
  - `preserve` compute_payout: preserved
  - `caller` compute_payout: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.