### FixAssist – qb_powerset
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.63s)
  - S: PASS (0.67s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` powerset: bug_discriminating
  - `generalize/differential` powerset: failing
  - `preserve` powerset: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` powerset

> Gợi ý tự động – người review quyết định. Không auto-merge.