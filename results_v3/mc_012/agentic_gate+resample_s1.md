### FixAssist – mc_012
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.07s)
  - S: PASS (1.1s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` compute_payout: bug_discriminating
  - `generalize/property` Over many in-period dates/amounts/copays, payout must be positive (bug yields 0): failing
  - `preserve` compute_payout: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` Over many in-period dates/amounts/copays, payout must be positive (bug yields 0)

> Gợi ý tự động – người review quyết định. Không auto-merge.