### FixAssist – qb_wrap
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.16s)
  - S: PASS (1.01s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` wrap: bug_discriminating
  - `generalize/property` Property: for many inputs, ''.join(lines) == text and every line length <= cols.: bug_discriminating
  - `preserve` wrap: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.