### FixAssist – bip_youtube-dl_11
- **Cổng 1 (bằng chứng):** `failing` – ❌ chưa đủ
  - B: FAIL (0.99s)
  - S: FAIL (0.93s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/5 hợp lệ
  - `repro` str_to_int: failing
  - `generalize/property` str_to_int: failing
  - `preserve` str_to_int: regressed
  - `caller` str_to_int: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve` str_to_int: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` str_to_int

> Gợi ý tự động – người review quyết định. Không auto-merge.