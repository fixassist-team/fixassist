### FixAssist – qb_sieve
- **Cổng 1 (bằng chứng):** `failing` – ❌ chưa đủ
  - B: FAIL (0.66s)
  - S: FAIL (0.66s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/5 hợp lệ
  - `repro` sieve: failing
  - `generalize/property` sieve: failing
  - `preserve` sieve: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `generalize/differential` sieve: failing
  - `repro` sieve: failing
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 2 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` sieve
  - `generalize/differential` sieve

> Gợi ý tự động – người review quyết định. Không auto-merge.