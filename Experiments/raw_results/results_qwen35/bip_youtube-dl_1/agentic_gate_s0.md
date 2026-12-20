### FixAssist – bip_youtube-dl_1
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.95s)
  - S: PASS (0.87s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 5/5 hợp lệ
  - `repro` match_str: bug_discriminating
  - `generalize/property` match_str: bug_discriminating
  - `preserve` match_str: preserved
  - `caller` _match_one: preserved
  - `repro` match_str: bug_discriminating

> Gợi ý tự động – người review quyết định. Không auto-merge.