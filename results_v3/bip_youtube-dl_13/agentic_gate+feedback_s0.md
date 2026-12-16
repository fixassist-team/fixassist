### FixAssist – bip_youtube-dl_13
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (2.1s)
  - S: PASS (1.59s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` urljoin: bug_discriminating
  - `generalize/property` Property over many inputs: whenever `path` is an absolute URL with a scheme (rtm: bug_discriminating
  - `preserve` urljoin: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.