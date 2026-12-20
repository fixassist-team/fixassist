### FixAssist – mc_009
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` load_claim: bug_discriminating
  - `generalize/property` load_claim: failing
  - `preserve` load_claim: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` load_claim

> Gợi ý tự động – người review quyết định. Không auto-merge.