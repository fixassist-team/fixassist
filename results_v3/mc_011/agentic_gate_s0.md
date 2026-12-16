### FixAssist – mc_011
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.02s)
  - S: PASS (1.12s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` compute_payout: bug_discriminating
  - `generalize/differential` Differential oracle over many inputs: payout must equal round_vnd(min(copay-adju: failing
  - `preserve` compute_payout: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` Differential oracle over many inputs: payout must equal round_vnd(min(copay-adju

> Gợi ý tự động – người review quyết định. Không auto-merge.