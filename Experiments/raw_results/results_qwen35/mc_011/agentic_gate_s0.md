### FixAssist – mc_011
- **Cổng 1 (bằng chứng):** `failing` – ❌ chưa đủ
  - B: FAIL (0.69s)
  - S: FAIL (0.65s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 5/5 hợp lệ
  - `repro` compute_payout: failing
  - `generalize/differential` compute_payout: failing
  - `preserve` compute_payout: preserved
  - `caller` compute_payout: preserved
  - `preserve` compute_payout: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` compute_payout

> Gợi ý tự động – người review quyết định. Không auto-merge.