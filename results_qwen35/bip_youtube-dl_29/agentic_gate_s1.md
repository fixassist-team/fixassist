### FixAssist – bip_youtube-dl_29
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.68s)
  - S: PASS (0.63s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/4 hợp lệ
  - `repro/literal` unified_strdate: bug_discriminating
  - `generalize/property` unified_strdate: failing
  - `preserve/literal` unified_strdate: preserved
  - `caller/literal` unified_strdate: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` unified_strdate

> Gợi ý tự động – người review quyết định. Không auto-merge.