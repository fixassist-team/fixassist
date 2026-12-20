### FixAssist – bip_youtube-dl_13
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.55s)
  - S: PASS (1.46s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` urljoin: bug_discriminating
  - `generalize/property` Property over many bases (http, https, bytes, protocol-relative, None, empty, sc: bug_discriminating
  - `preserve` urljoin: preserved
  - `caller` urljoin: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.