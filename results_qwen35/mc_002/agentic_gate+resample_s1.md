### FixAssist – mc_002
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.65s)
  - S: PASS (0.61s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/5 hợp lệ
  - `repro` round_vnd: bug_discriminating
  - `generalize/differential` round_vnd: failing
  - `preserve` round_vnd: preserved
  - `caller` round_vnd: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `caller` round_vnd: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` round_vnd

> Gợi ý tự động – người review quyết định. Không auto-merge.