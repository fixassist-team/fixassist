### FixAssist – mc_001
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.42s)
  - S: PASS (1.01s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` parse_amount: bug_discriminating
  - `generalize/differential` Differential oracle over many VN-format inputs: parse_amount must treat ',' as d: bug_discriminating
  - `preserve` parse_amount: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.