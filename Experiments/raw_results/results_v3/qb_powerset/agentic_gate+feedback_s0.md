### FixAssist – qb_powerset
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.11s)
  - S: PASS (0.9s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` powerset: bug_discriminating
  - `generalize/differential` Over many distinct inputs, powerset output must be exactly all 2^n subsets (comp: bug_discriminating
  - `preserve` The empty-input base case returns [[]] in both original and patched code; the fi: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.