### FixAssist – mc_006
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.64s)
  - S: PASS (0.61s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/5 hợp lệ
  - `repro` Policy.is_service_excluded: bug_discriminating
  - `generalize/differential` Policy.is_service_excluded: failing
  - `preserve` Policy.is_service_excluded: regressed
  - `caller` Policy.is_service_excluded: loại – B contract: FAILS on the original code (rc=1), so it is not behavior to preserve
  - `preserve` Policy.is_service_excluded: regressed
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` Policy.is_service_excluded

> Gợi ý tự động – người review quyết định. Không auto-merge.