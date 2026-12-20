### FixAssist – mc_002
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.66s)
  - S: PASS (0.61s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/5 hợp lệ
  - `repro` round_vnd: bug_discriminating
  - `generalize/literal` round_vnd: bug_discriminating
  - `preserve` round_vnd: preserved
  - `caller` round_vnd: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` round_vnd: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.