### FixAssist – mc_008
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.67s)
  - S: PASS (0.58s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/5 hợp lệ
  - `repro` dedupe_items: bug_discriminating
  - `generalize/property` dedupe_items: bug_discriminating
  - `preserve` dedupe_items: preserved
  - `caller` dedupe_items: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve` dedupe_items: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.