### FixAssist – qb_sqrt
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (61.0s)
  - S: PASS (0.98s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` sqrt: bug_discriminating
  - `generalize/differential` Differential oracle against math.sqrt over many inputs: the result must lie with: bug_discriminating
  - `preserve` sqrt: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.