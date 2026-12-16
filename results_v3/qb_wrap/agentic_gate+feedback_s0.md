### FixAssist – qb_wrap
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (62.67s)
  - S: PASS (0.94s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 5/5 hợp lệ
  - `repro` wrap: failing
  - `generalize/property` Over many inputs (including leading/multiple spaces and random strings), wrap mu: failing
  - `repro` Replaces the earlier repro whose concatenation assertion was too strong (this im: bug_discriminating
  - `generalize/property` Property check over many inputs (fixed edge cases plus 20 seeded random strings : bug_discriminating
  - `preserve` Behavior on inputs that already work (no leading-space remainder, no-word-break : preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` Over many inputs (including leading/multiple spaces and random strings), wrap mu

> Gợi ý tự động – người review quyết định. Không auto-merge.