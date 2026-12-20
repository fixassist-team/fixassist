### FixAssist – mc_009
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.17s)
  - S: PASS (1.07s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` load_claim: bug_discriminating
  - `generalize/property` Over many randomized sequences: any claim loaded without a 'diagnoses' key gets : failing
  - `preserve` load_claim: preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/property` Over many randomized sequences: any claim loaded without a 'diagnoses' key gets 

> Gợi ý tự động – người review quyết định. Không auto-merge.