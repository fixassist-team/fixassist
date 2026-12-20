### FixAssist – qb_next_permutation
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.24s)
  - S: PASS (1.16s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` next_permutation: bug_discriminating
  - `generalize/differential` Differential oracle against itertools.permutations in sorted order: output must : failing
  - `preserve` next_permutation: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` Differential oracle against itertools.permutations in sorted order: output must 

> Gợi ý tự động – người review quyết định. Không auto-merge.