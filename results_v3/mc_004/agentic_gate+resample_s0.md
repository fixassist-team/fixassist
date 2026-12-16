### FixAssist – mc_004
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.01s)
  - S: PASS (0.9s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` is_within_coverage: bug_discriminating
  - `generalize/differential` is_within_coverage: bug_discriminating
  - `preserve` is_within_coverage: preserved
  - `caller` Policy.covers: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.