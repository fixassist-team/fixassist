### FixAssist – qb_levenshtein
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.65s)
  - S: PASS (0.56s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` levenshtein: bug_discriminating
  - `generalize/differential` levenshtein: failing
  - `preserve` levenshtein: preserved
  - `caller` levenshtein: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` levenshtein

> Gợi ý tự động – người review quyết định. Không auto-merge.