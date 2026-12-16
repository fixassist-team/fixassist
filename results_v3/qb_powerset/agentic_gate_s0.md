### FixAssist – qb_powerset
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.07s)
  - S: PASS (1.16s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` powerset: bug_discriminating
  - `generalize/differential` Differential oracle against itertools.combinations over many inputs: output must: bug_discriminating
  - `preserve` powerset: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.