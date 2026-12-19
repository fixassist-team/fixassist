### FixAssist – qb_gcd
- **Cổng 1 (bằng chứng):** `failing` – ❌ chưa đủ
  - B: FAIL (0.6s)
  - S: FAIL (0.65s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 5/5 hợp lệ
  - `repro` gcd: failing
  - `generalize/differential` gcd: failing
  - `preserve` gcd: preserved
  - `caller` gcd: preserved
  - `repro` gcd: failing
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` gcd

> Gợi ý tự động – người review quyết định. Không auto-merge.