### FixAssist – mc_011
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.99s)
  - S: PASS (1.34s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` compute_payout: bug_discriminating
  - `generalize/differential` Differential oracle: payout must equal round_vnd(min(apply_copay(covered), remai: bug_discriminating
  - `preserve` compute_payout: preserved
  - `caller` mini_claim/report.py::summarize: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.