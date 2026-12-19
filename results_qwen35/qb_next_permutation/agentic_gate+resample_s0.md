### FixAssist – qb_next_permutation
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.66s)
  - S: PASS (0.62s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` next_permutation: bug_discriminating
  - `generalize/differential` next_permutation: failing
  - `preserve` next_permutation: preserved
  - `preserve/property` next_permutation: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` next_permutation

> Gợi ý tự động – người review quyết định. Không auto-merge.