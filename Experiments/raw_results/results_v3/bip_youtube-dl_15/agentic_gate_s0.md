### FixAssist – bip_youtube-dl_15
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.62s)
  - S: PASS (1.21s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` js_to_json: bug_discriminating
  - `generalize/property` Property: for many numeric literals (plain, decimal, scientific, negative, bound: bug_discriminating
  - `preserve` Existing correct behavior of js_to_json (booleans, null, quoted strings, hex/oct: preserved
  - `caller` Call sites (extractors using _parse_json with transform_source=js_to_json) keep : preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.