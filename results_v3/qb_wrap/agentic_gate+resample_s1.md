### FixAssist – qb_wrap
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (4.31s)
  - S: PASS (1.07s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 5/5 hợp lệ
  - `repro` wrap: failing
  - `generalize/property` Property check over many inputs (fixed and randomized, seeded): wrap must termin: failing
  - `repro` wrap: bug_discriminating
  - `generalize/property` Replaces the earlier generalize check (concatenation-equality was too strong: th: bug_discriminating
  - `preserve` wrap: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` Property check over many inputs (fixed and randomized, seeded): wrap must termin

> Gợi ý tự động – người review quyết định. Không auto-merge.