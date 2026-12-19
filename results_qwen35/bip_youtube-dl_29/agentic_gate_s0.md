### FixAssist – bip_youtube-dl_29
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.64s)
  - S: PASS (0.66s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/4 hợp lệ
  - `repro` unified_strdate: bug_discriminating
  - `generalize/property` unified_strdate: bug_discriminating
  - `preserve` unified_strdate: preserved
  - `caller` unified_strdate: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.