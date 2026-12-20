### FixAssist – mc_002
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.65s)
  - S: PASS (0.62s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/5 hợp lệ
  - `repro/literal` round_vnd: bug_discriminating
  - `generalize/property` round_vnd: bug_discriminating
  - `preserve/literal` round_vnd: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve/literal` round_vnd: preserved
  - `caller/literal` round_vnd: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.