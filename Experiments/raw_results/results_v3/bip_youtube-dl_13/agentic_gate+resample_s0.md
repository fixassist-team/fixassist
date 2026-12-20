### FixAssist – bip_youtube-dl_13
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.36s)
  - S: PASS (1.26s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` urljoin: bug_discriminating
  - `generalize/property` Property: whenever `path` is an absolute URL carrying a scheme (RFC 3986 scheme : bug_discriminating
  - `preserve` urljoin: preserved
  - `caller` urljoin: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.