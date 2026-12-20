### FixAssist – mc_011
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.08s)
  - S: PASS (0.93s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` compute_payout: bug_discriminating
  - `generalize/differential` Differential oracle over many inputs: payout must equal round_vnd(min(apply_copa: bug_discriminating
  - `preserve` compute_payout: preserved
  - `caller` summarize: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.