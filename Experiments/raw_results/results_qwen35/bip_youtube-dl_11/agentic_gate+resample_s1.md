### FixAssist – bip_youtube-dl_11
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.91s)
  - S: PASS (0.94s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` str_to_int: bug_discriminating
  - `generalize/property` str_to_int: bug_discriminating
  - `preserve` str_to_int: preserved
  - `caller` str_to_int: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.