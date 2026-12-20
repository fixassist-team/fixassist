### FixAssist – qb_to_base
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.69s)
  - S: PASS (0.64s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 5/5 hợp lệ
  - `repro` to_base: bug_discriminating
  - `generalize/property` to_base: failing
  - `preserve` to_base: preserved
  - `generalize/property` to_base: failing
  - `preserve` to_base: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 2 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` to_base
  - `generalize/property` to_base

> Gợi ý tự động – người review quyết định. Không auto-merge.