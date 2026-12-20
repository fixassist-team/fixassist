### FixAssist – mc_004
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.38s)
  - S: PASS (0.93s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` is_within_coverage: bug_discriminating
  - `generalize/property` is_within_coverage: bug_discriminating
  - `preserve` Policy.covers: preserved
  - `caller` Policy.covers: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.