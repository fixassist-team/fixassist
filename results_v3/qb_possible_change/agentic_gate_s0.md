### FixAssist – qb_possible_change
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.06s)
  - S: PASS (0.87s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` possible_change: bug_discriminating
  - `generalize/differential` Differential check against an independent DP reference counting coin-change ways: failing
  - `preserve` possible_change: regressed
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` Differential check against an independent DP reference counting coin-change ways

> Gợi ý tự động – người review quyết định. Không auto-merge.