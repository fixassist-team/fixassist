### FixAssist – qb_kth
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (0.93s)
  - S: PASS (0.9s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` kth: bug_discriminating
  - `generalize/differential` Differential oracle: kth(arr,k) must equal sorted(arr)[k] over many arrays (dupl: bug_discriminating
  - `preserve` kth: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.