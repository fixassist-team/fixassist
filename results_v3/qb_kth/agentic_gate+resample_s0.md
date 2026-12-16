### FixAssist – qb_kth
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.12s)
  - S: PASS (0.92s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` kth([1,2,3],2) should return the 3rd-lowest element (3); original code recurses : bug_discriminating
  - `generalize/differential` Differential oracle: kth(arr,k) must equal sorted(arr)[k] over many random array: bug_discriminating
  - `preserve` Cases where the original code is already correct (pivot branch, single element, : preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.