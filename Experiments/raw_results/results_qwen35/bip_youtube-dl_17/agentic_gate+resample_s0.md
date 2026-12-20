### FixAssist – bip_youtube-dl_17
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.89s)
  - S: PASS (0.83s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/5 hợp lệ
  - `repro` cli_bool_option: bug_discriminating
  - `generalize/property` cli_bool_option: bug_discriminating
  - `preserve` cli_bool_option: preserved
  - `caller` cli_bool_option: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `repro` cli_bool_option: bug_discriminating

> Gợi ý tự động – người review quyết định. Không auto-merge.