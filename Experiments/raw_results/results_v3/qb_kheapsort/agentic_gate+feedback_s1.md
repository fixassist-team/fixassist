### FixAssist – qb_kheapsort
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.24s)
  - S: PASS (1.18s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` kheapsort: bug_discriminating
  - `generalize/differential` Over many k-displaced inputs (constructed by rotating blocks of size k+1, guaran: bug_discriminating
  - `preserve` kheapsort: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.