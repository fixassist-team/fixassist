### FixAssist – bip_youtube-dl_1
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.51s)
  - S: PASS (1.28s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` _match_one: bug_discriminating
  - `generalize/property` Checks the boolean unary-filter failure mode over many values: '' must not match: bug_discriminating
  - `preserve` _match_one: preserved
  - `caller` _match_one: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.