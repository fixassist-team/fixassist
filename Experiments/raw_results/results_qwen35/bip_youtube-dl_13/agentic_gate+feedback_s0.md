### FixAssist – bip_youtube-dl_13
- **Cổng 1 (bằng chứng):** `error` – ❌ chưa đủ
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 1/5 hợp lệ
  - `repro` urljoin: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
  - `repro` urljoin: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
  - `generalize/property` urljoin: loại – B contract: PASSES on the buggy code, so it does not reproduce the bug
  - `preserve` urljoin: regressed
  - `caller` urljoin: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve

> Gợi ý tự động – người review quyết định. Không auto-merge.