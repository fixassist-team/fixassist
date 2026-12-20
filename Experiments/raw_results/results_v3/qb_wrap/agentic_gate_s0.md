### FixAssist – qb_wrap
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (3.08s)
  - S: PASS (1.01s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 5/5 hợp lệ
  - `repro` wrap: failing
  - `repro` wrap: failing
  - `generalize/property` wrap: failing
  - `repro` wrap: bug_discriminating
  - `generalize/property` Property check (supersedes check #3, whose concatenation assertion is not guaran: bug_discriminating
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` wrap

> Gợi ý tự động – người review quyết định. Không auto-merge.