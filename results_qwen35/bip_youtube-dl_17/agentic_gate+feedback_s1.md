### FixAssist – bip_youtube-dl_17
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/4 hợp lệ
  - `repro` cli_bool_option: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
  - `generalize/property` cli_bool_option: failing
  - `preserve` cli_bool_option: preserved
  - `caller` cli_bool_option: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` cli_bool_option

> Gợi ý tự động – người review quyết định. Không auto-merge.