### FixAssist – mc_008
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.67s)
  - S: PASS (0.62s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 5/5 hợp lệ
  - `repro` dedupe_items: bug_discriminating
  - `generalize/property` dedupe_items: bug_discriminating
  - `preserve` dedupe_items: preserved
  - `caller` dedupe_items: preserved
  - `preserve` dedupe_items: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.