### FixAssist – mc_003
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.66s)
  - S: PASS (0.62s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/4 hợp lệ
  - `repro` format_vnd: bug_discriminating
  - `generalize/differential` format_vnd: bug_discriminating
  - `preserve` format_vnd: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` format_vnd: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.