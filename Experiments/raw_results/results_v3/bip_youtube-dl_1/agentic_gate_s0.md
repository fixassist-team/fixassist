### FixAssist – bip_youtube-dl_1
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (2.4s)
  - S: PASS (2.28s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` _match_one: bug_discriminating
  - `generalize/property` Over many value types, unary 'key' and '!key' must be exact negations, and False: bug_discriminating
  - `preserve` _match_one: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.