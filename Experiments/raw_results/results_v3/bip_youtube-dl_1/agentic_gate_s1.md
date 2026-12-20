### FixAssist – bip_youtube-dl_1
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.29s)
  - S: PASS (1.32s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` _match_one: bug_discriminating
  - `generalize/property` Property: unary filter 'key' matches iff value is truthy-present, and '!key' is : bug_discriminating
  - `preserve` _match_one: preserved
  - `caller` match_str: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.