### FixAssist – mc_001
- **Cổng 1 (bằng chứng):** `bug_discriminating` – ✅ hợp lệ
  - B: FAIL (1.12s)
  - S: PASS (1.35s)
- **Cổng 2 (ảnh hưởng):** 🟢 LOW
- **Check do validator sinh:** 3/3 hợp lệ
  - `repro` parse_amount: bug_discriminating
  - `generalize/literal` Decimal-comma parsing over many VN-format inputs; expected values follow the doc: bug_discriminating
  - `preserve` parse_amount: preserved

> Gợi ý tự động – người review quyết định. Không auto-merge.