### FixAssist – qb_subsequences
- **Cổng 1 (bằng chứng):** `failing` – ❌ chưa đủ
  - B: FAIL (1.09s)
  - S: FAIL (0.95s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` subsequences: failing
  - `generalize/differential` Differential oracle: output must equal all k-combinations of range(a,b) (as sort: failing
  - `preserve` subsequences: regressed
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` Differential oracle: output must equal all k-combinations of range(a,b) (as sort

> Gợi ý tự động – người review quyết định. Không auto-merge.