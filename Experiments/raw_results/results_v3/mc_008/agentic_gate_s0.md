### FixAssist – mc_008
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.99s)
  - S: PASS (1.29s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` dedupe_items: bug_discriminating
  - `generalize/differential` dedupe_items: bug_discriminating
  - `preserve` dedupe_items: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.