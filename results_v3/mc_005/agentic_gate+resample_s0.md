### FixAssist – mc_005
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.15s)
  - S: PASS (1.26s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` load_policy: bug_discriminating
  - `generalize/property` Property: load_policy never raises when excluded_services is absent/None (empty : failing
  - `generalize/property` Property: load_policy never raises when excluded_services is absent (empty list,: bug_discriminating
  - `preserve` load_policy: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` Property: load_policy never raises when excluded_services is absent/None (empty 

> Gợi ý tự động – người review quyết định. Không auto-merge.