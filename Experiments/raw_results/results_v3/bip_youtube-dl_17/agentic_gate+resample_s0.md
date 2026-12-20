### FixAssist – bip_youtube-dl_17
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.35s)
  - S: PASS (1.36s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` cli_bool_option: bug_discriminating
  - `generalize/property` Property: absent/None param yields empty list across many inputs, not just the s: bug_discriminating
  - `preserve` cli_bool_option: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.