### FixAssist – qb_powerset
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.66s)
  - S: PASS (0.62s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 2/4 hợp lệ
  - `repro` powerset: bug_discriminating
  - `generalize/property` powerset: failing
  - `preserve` powerset: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve` powerset: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` powerset

> Gợi ý tự động – người review quyết định. Không auto-merge.