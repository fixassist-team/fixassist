### FixAssist – mc_004
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.03s)
  - S: PASS (1.04s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` is_within_coverage: bug_discriminating
  - `generalize/property` is_within_coverage: bug_discriminating
  - `preserve` Policy.covers / is_within_coverage: preserved
  - `caller` Policy.covers: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.