### FixAssist – qb_kheapsort
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.13s)
  - S: PASS (1.06s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` kheapsort: bug_discriminating
  - `generalize/property` Property: for many random arrays with k equal to the actual max displacement, kh: bug_discriminating
  - `preserve` kheapsort: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.