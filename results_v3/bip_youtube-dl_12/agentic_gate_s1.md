### FixAssist – bip_youtube-dl_12
- **Cổng 1 (bằng chứng):** `failing` – ❌ chưa đủ
  - B: FAIL (1.47s)
  - S: FAIL (1.71s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` YoutubeDL._build_format_filter: failing
  - `generalize/differential` Differential oracle: for many string filter specs (all four operators, negated a: failing
  - `preserve` YoutubeDL._build_format_filter: preserved
  - `caller` YoutubeDL.build_format_selector (caller of _build_format_filter): preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` Differential oracle: for many string filter specs (all four operators, negated a

> Gợi ý tự động – người review quyết định. Không auto-merge.