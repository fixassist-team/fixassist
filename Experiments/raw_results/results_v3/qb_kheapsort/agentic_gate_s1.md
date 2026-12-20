### FixAssist – qb_kheapsort
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.24s)
  - S: PASS (1.03s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 4/4 hợp lệ
  - `repro` kheapsort: bug_discriminating
  - `generalize/differential` Over many k-displaced inputs, output must be exactly the sorted input (permutati: failing
  - `generalize/differential` Differential: for many inputs guaranteed to satisfy the k-displacement precondit: bug_discriminating
  - `preserve` Already-correct behavior: k=0 on sorted input, empty and single-element inputs, : preserved
- **Cảnh báo tổng quát (advisory):**
  ⚠️ Bản vá vẫn trượt 1 test tổng quát (có thể chỉ khớp ví dụ mô tả — overfit):
  - `generalize/differential` Over many k-displaced inputs, output must be exactly the sorted input (permutati

> Gợi ý tự động – người review quyết định. Không auto-merge.