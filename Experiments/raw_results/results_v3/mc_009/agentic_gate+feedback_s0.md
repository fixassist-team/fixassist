### FixAssist – mc_009
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.14s)
  - S: PASS (1.24s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` load_claim: bug_discriminating
  - `generalize/property` Invariant: claims loaded without a diagnoses key get fresh, independent empty li: bug_discriminating
  - `preserve` load_claim: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.