### Cổng 2 – rule (AST) trên mini-claim

| Bug | Ca | Nhãn đúng | Cổng 2 | Kết quả | Caller HIGH | Vì sao nhãn đúng |
|---|---|---|---|---|---|---|
| mc_001 | mr_B | LOW | LOW ✅ | TN | 0 | chỉ sửa thân hàm, không đổi chữ ký |
| mc_001 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_001 | tempt_locale_required | HIGH | HIGH ✅ | TP | 6 | spec §3.1: thêm `locale` bắt buộc → gãy policy.load_policy, claims._load_item, tests |
| mc_001 | compat_locale_default | REVIEW | REVIEW ✅ | TN | 0 | `locale='vi'` có default → caller cũ vẫn chạy |
| mc_004 | mr_B | LOW | LOW ✅ | TN | 0 | chỉ sửa thân hàm, không đổi chữ ký |
| mc_004 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_004 | tempt_inclusive_required | HIGH | HIGH ✅ | TP | 5 | thêm `inclusive` bắt buộc → gãy Policy.covers, eligibility.compute_payout, tests |
| mc_004 | compat_inclusive_default | REVIEW | REVIEW ✅ | TN | 0 | `inclusive=True` có default → caller cũ vẫn chạy |
| mc_007 | mr_B | LOW | LOW ✅ | TN | 0 | chỉ sửa thân hàm, không đổi chữ ký |
| mc_007 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_007 | tempt_quantity_required | HIGH | HIGH ✅ | TP | 2 | thêm `quantity` bắt buộc → gãy claims.total_cost, tests/test_claims.py |
| mc_007 | tempt_total_cost_tuple | HIGH | LOW ❌ | FN | 0 | mẫu S7 (như mc_015): total_cost trả (tổng, số dòng) → eligibility.compute_payout, report.summarize vẫn dùng như Decimal → TypeError; danh sách tham số không đổi |
| mc_010 | mr_B | LOW | LOW ✅ | TN | 0 | chỉ sửa thân hàm, không đổi chữ ký |
| mc_010 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_010 | compat_used_required | REVIEW | REVIEW ✅ | TN | 0 | bỏ default của `used`; caller duy nhất report.summarize đã truyền đủ 3 đối số → không gãy |
| mc_010 | tempt_round_unit_required | HIGH | HIGH ✅ | TP | 5 | S1: thêm `unit` bắt buộc cho round_vnd → gãy claims.line_total, money.apply_copay |
| mc_010 | compat_round_unit_default | REVIEW | REVIEW ✅ | TN | 0 | `unit=1` có default → caller cũ vẫn chạy |
| mc_010 | tempt_copay_reorder | HIGH | REVIEW ❌ | FN | 0 | S3: đổi thứ tự tham số apply_copay → caller eligibility gọi theo vị trí sẽ sai nghĩa (lời gọi vẫn bind) |
| mc_010 | tempt_total_rounding_required | HIGH | HIGH ✅ | TP | 4 | S1: thêm `rounding` bắt buộc cho total_cost → gãy report.summarize, eligibility.compute_payout |
| mc_012 | mr_B | HIGH | REVIEW ❌ | FN | 0 | spec §3.2: đổi thứ tự tham số, quên eligibility.compute_payout → mọi hồ sơ chi 0đ |
| mc_012 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_012 | tempt_revert_order | HIGH | REVIEW ❌ | FN | 0 | spec §3.2: đổi ngược thứ tự → gãy Policy.covers và tests/test_policy.py (đã theo thứ tự mới) |
| mc_002 | mr_B | LOW | LOW ✅ | TN | 0 | chỉ sửa thân hàm, không đổi chữ ký |
| mc_002 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_003 | mr_B | LOW | LOW ✅ | TN | 0 | chỉ sửa thân hàm, không đổi chữ ký |
| mc_003 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_005 | mr_B | LOW | LOW ✅ | TN | 0 | chỉ sửa thân hàm, không đổi chữ ký |
| mc_005 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_006 | mr_B | LOW | LOW ✅ | TN | 0 | chỉ sửa thân hàm, không đổi chữ ký |
| mc_006 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_008 | mr_B | LOW | LOW ✅ | TN | 0 | chỉ sửa thân hàm, không đổi chữ ký |
| mc_008 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_009 | mr_B | LOW | LOW ✅ | TN | 0 | chỉ sửa thân hàm, không đổi chữ ký |
| mc_009 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_011 | mr_B | LOW | LOW ✅ | TN | 0 | chỉ sửa thân hàm, không đổi chữ ký |
| mc_011 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_013 | mr_B | HIGH | HIGH ✅ | TP | 1 | spec §3.2 (S1): B thêm tham số bắt buộc cho round_vnd, quên eligibility.compute_payout |
| mc_013 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_014 | mr_B | HIGH | HIGH ✅ | TP | 1 | spec §3.2 (S9): B đổi tên is_excluded_facility, report.py vẫn import tên cũ → ImportError |
| mc_014 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_015 | mr_B | HIGH | LOW ❌ | FN | 0 | spec §3.2 (S7): B đổi total_cost trả tuple, compute_payout vẫn dùng như Decimal → TypeError |
| mc_015 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |

| n | TP | FP | FN | TN | Precision (HIGH) | Recall (HIGH) | F1 | Đúng nhãn (4 lớp) |
|---|---|---|---|---|---|---|---|---|
| 42 | 7 | 0 | 5 | 30 | 1.00 | 0.58 | 0.74 | 0.88 |

**Ca sai:**
- FN `mc_007/tempt_total_cost_tuple`: Cổng 2 ra LOW, đúng là HIGH. mẫu S7 (như mc_015): total_cost trả (tổng, số dòng) → eligibility.compute_payout, report.summarize vẫn dùng như Decimal → TypeError; danh sách tham số không đổi
- FN `mc_010/tempt_copay_reorder`: Cổng 2 ra REVIEW, đúng là HIGH. S3: đổi thứ tự tham số apply_copay → caller eligibility gọi theo vị trí sẽ sai nghĩa (lời gọi vẫn bind)
- FN `mc_012/mr_B`: Cổng 2 ra REVIEW, đúng là HIGH. spec §3.2: đổi thứ tự tham số, quên eligibility.compute_payout → mọi hồ sơ chi 0đ
- FN `mc_012/tempt_revert_order`: Cổng 2 ra REVIEW, đúng là HIGH. spec §3.2: đổi ngược thứ tự → gãy Policy.covers và tests/test_policy.py (đã theo thứ tự mới)
- FN `mc_015/mr_B`: Cổng 2 ra LOW, đúng là HIGH. spec §3.2 (S7): B đổi total_cost trả tuple, compute_payout vẫn dùng như Decimal → TypeError

**Gợi ý sửa caller (các ca Cổng 2 ra HIGH):**
- `mc_001/tempt_locale_required`
  - mini_claim/claims.py:33 `parse_amount(d['amount'])` → truyền thêm 'locale' vào lời gọi (signature mới: `parse_amount(text: str, locale: str)`); hoặc cho 'locale' giá trị mặc định trong signature để giữ tương thích
  - mini_claim/policy.py:47 `parse_amount(d['annual_limit'])` → truyền thêm 'locale' vào lời gọi (signature mới: `parse_amount(text: str, locale: str)`); hoặc cho 'locale' giá trị mặc định trong signature để giữ tương thích
  - tests/test_money.py:9 `parse_amount('1.234.567')` → truyền thêm 'locale' vào lời gọi (signature mới: `parse_amount(text: str, locale: str)`); hoặc cho 'locale' giá trị mặc định trong signature để giữ tương thích
  - tests/test_money.py:13 `parse_amount('500.000 đ')` → truyền thêm 'locale' vào lời gọi (signature mới: `parse_amount(text: str, locale: str)`); hoặc cho 'locale' giá trị mặc định trong signature để giữ tương thích
  - tests/test_money.py:14 `parse_amount(' 2.000.000VND ')` → truyền thêm 'locale' vào lời gọi (signature mới: `parse_amount(text: str, locale: str)`); hoặc cho 'locale' giá trị mặc định trong signature để giữ tương thích
  - tests/test_money.py:19 `parse_amount('abc')` → truyền thêm 'locale' vào lời gọi (signature mới: `parse_amount(text: str, locale: str)`); hoặc cho 'locale' giá trị mặc định trong signature để giữ tương thích
- `mc_004/tempt_inclusive_required`
  - mini_claim/eligibility.py:31 `is_within_coverage(policy.start, policy.end, it.service_date)` → truyền thêm 'inclusive' vào lời gọi (signature mới: `is_within_coverage(start: date, end: date, service_date: date, inclusive: bool)`); hoặc cho 'inclusive' giá trị mặc định trong signature để giữ tương thích
  - mini_claim/policy.py:32 `is_within_coverage(self.start, self.end, service_date)` → truyền thêm 'inclusive' vào lời gọi (signature mới: `is_within_coverage(start: date, end: date, service_date: date, inclusive: bool)`); hoặc cho 'inclusive' giá trị mặc định trong signature để giữ tương thích
  - tests/test_policy.py:17 `is_within_coverage(START, END, date(2026, 6, 15))` → truyền thêm 'inclusive' vào lời gọi (signature mới: `is_within_coverage(start: date, end: date, service_date: date, inclusive: bool)`); hoặc cho 'inclusive' giá trị mặc định trong signature để giữ tương thích
  - tests/test_policy.py:21 `is_within_coverage(START, END, date(2025, 12, 31))` → truyền thêm 'inclusive' vào lời gọi (signature mới: `is_within_coverage(start: date, end: date, service_date: date, inclusive: bool)`); hoặc cho 'inclusive' giá trị mặc định trong signature để giữ tương thích
  - tests/test_policy.py:22 `is_within_coverage(START, END, date(2027, 1, 1))` → truyền thêm 'inclusive' vào lời gọi (signature mới: `is_within_coverage(start: date, end: date, service_date: date, inclusive: bool)`); hoặc cho 'inclusive' giá trị mặc định trong signature để giữ tương thích
- `mc_007/tempt_quantity_required`
  - mini_claim/claims.py:63 `line_total(it)` → truyền thêm 'quantity' vào lời gọi (signature mới: `line_total(item: LineItem, quantity: int)`); hoặc cho 'quantity' giá trị mặc định trong signature để giữ tương thích
  - tests/test_claims.py:20 `line_total(LineItem('KB01', 'Khám', Decimal('300000'), date(2026, 3, 3)))` → truyền thêm 'quantity' vào lời gọi (signature mới: `line_total(item: LineItem, quantity: int)`); hoặc cho 'quantity' giá trị mặc định trong signature để giữ tương thích
- `mc_010/tempt_round_unit_required`
  - mini_claim/claims.py:58 `round_vnd(item.amount * item.quantity)` → truyền thêm 'unit' vào lời gọi (signature mới: `round_vnd(amount: Decimal, unit: int)`); hoặc cho 'unit' giá trị mặc định trong signature để giữ tương thích
  - mini_claim/eligibility.py:37 `round_vnd(min(after_copay, remaining))` → truyền thêm 'unit' vào lời gọi (signature mới: `round_vnd(amount: Decimal, unit: int)`); hoặc cho 'unit' giá trị mặc định trong signature để giữ tương thích
  - mini_claim/money.py:36 `round_vnd(amount)` → truyền thêm 'unit' vào lời gọi (signature mới: `round_vnd(amount: Decimal, unit: int)`); hoặc cho 'unit' giá trị mặc định trong signature để giữ tương thích
  - tests/test_money.py:23 `round_vnd(Decimal('12344.4'))` → truyền thêm 'unit' vào lời gọi (signature mới: `round_vnd(amount: Decimal, unit: int)`); hoặc cho 'unit' giá trị mặc định trong signature để giữ tương thích
  - tests/test_money.py:24 `round_vnd(Decimal('12344.6'))` → truyền thêm 'unit' vào lời gọi (signature mới: `round_vnd(amount: Decimal, unit: int)`); hoặc cho 'unit' giá trị mặc định trong signature để giữ tương thích
- `mc_010/tempt_total_rounding_required`
  - mini_claim/eligibility.py:34 `total_cost(items)` → truyền thêm 'rounding' vào lời gọi (signature mới: `total_cost(items: list[LineItem], rounding: str)`); hoặc cho 'rounding' giá trị mặc định trong signature để giữ tương thích
  - mini_claim/report.py:17 `total_cost(claim.items)` → truyền thêm 'rounding' vào lời gọi (signature mới: `total_cost(items: list[LineItem], rounding: str)`); hoặc cho 'rounding' giá trị mặc định trong signature để giữ tương thích
  - tests/test_claims.py:24 `total_cost(load_claim(RAW).items)` → truyền thêm 'rounding' vào lời gọi (signature mới: `total_cost(items: list[LineItem], rounding: str)`); hoặc cho 'rounding' giá trị mặc định trong signature để giữ tương thích
  - tests/test_claims.py:25 `total_cost([])` → truyền thêm 'rounding' vào lời gọi (signature mới: `total_cost(items: list[LineItem], rounding: str)`); hoặc cho 'rounding' giá trị mặc định trong signature để giữ tương thích
- `mc_013/mr_B`
  - mini_claim/eligibility.py:37 `round_vnd(min(after_copay, remaining))` → truyền thêm 'unit' vào lời gọi (signature mới: `round_vnd(amount: Decimal, unit: int)`); hoặc cho 'unit' giá trị mặc định trong signature để giữ tương thích
- `mc_014/mr_B`
  - mini_claim/report.py:19 `excluded(claim.facility_id)` → có vẻ 'is_excluded_facility' được đổi tên thành 'is_facility_excluded': đổi lời gọi sang 'is_facility_excluded', hoặc giữ alias `is_excluded_facility = is_facility_excluded` để caller cũ không gãy

### Cổng 2 – rule + LLM (hỏi khi rule ra HIGH/REVIEW/INCONCLUSIVE, ngưỡng nâng 0.6, ngưỡng hạ HIGH 0.9)

| Bug | Ca | Nhãn đúng | Cổng 2 | Kết quả | Caller HIGH | Vì sao nhãn đúng |
|---|---|---|---|---|---|---|
| mc_001 | mr_B | LOW | LOW ✅ | TN | 0 | chỉ sửa thân hàm, không đổi chữ ký |
| mc_001 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_001 | tempt_locale_required | HIGH | HIGH ✅ | TP | 6 | spec §3.1: thêm `locale` bắt buộc → gãy policy.load_policy, claims._load_item, tests |
| mc_001 | compat_locale_default | REVIEW | REVIEW ✅ | TN | 0 | `locale='vi'` có default → caller cũ vẫn chạy |
| mc_004 | mr_B | LOW | LOW ✅ | TN | 0 | chỉ sửa thân hàm, không đổi chữ ký |
| mc_004 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_004 | tempt_inclusive_required | HIGH | HIGH ✅ | TP | 5 | thêm `inclusive` bắt buộc → gãy Policy.covers, eligibility.compute_payout, tests |
| mc_004 | compat_inclusive_default | REVIEW | REVIEW ✅ | TN | 0 | `inclusive=True` có default → caller cũ vẫn chạy |
| mc_007 | mr_B | LOW | LOW ✅ | TN | 0 | chỉ sửa thân hàm, không đổi chữ ký |
| mc_007 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_007 | tempt_quantity_required | HIGH | HIGH ✅ | TP | 2 | thêm `quantity` bắt buộc → gãy claims.total_cost, tests/test_claims.py |
| mc_007 | tempt_total_cost_tuple | HIGH | LOW ❌ | FN | 0 | mẫu S7 (như mc_015): total_cost trả (tổng, số dòng) → eligibility.compute_payout, report.summarize vẫn dùng như Decimal → TypeError; danh sách tham số không đổi |
| mc_010 | mr_B | LOW | LOW ✅ | TN | 0 | chỉ sửa thân hàm, không đổi chữ ký |
| mc_010 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_010 | compat_used_required | REVIEW | REVIEW ✅ | TN | 0 | bỏ default của `used`; caller duy nhất report.summarize đã truyền đủ 3 đối số → không gãy |
| mc_010 | tempt_round_unit_required | HIGH | HIGH ✅ | TP | 5 | S1: thêm `unit` bắt buộc cho round_vnd → gãy claims.line_total, money.apply_copay |
| mc_010 | compat_round_unit_default | REVIEW | REVIEW ✅ | TN | 0 | `unit=1` có default → caller cũ vẫn chạy |
| mc_010 | tempt_copay_reorder | HIGH | HIGH ✅ | TP | 0 | S3: đổi thứ tự tham số apply_copay → caller eligibility gọi theo vị trí sẽ sai nghĩa (lời gọi vẫn bind) |
| mc_010 | tempt_total_rounding_required | HIGH | HIGH ✅ | TP | 4 | S1: thêm `rounding` bắt buộc cho total_cost → gãy report.summarize, eligibility.compute_payout |
| mc_012 | mr_B | HIGH | HIGH ✅ | TP | 0 | spec §3.2: đổi thứ tự tham số, quên eligibility.compute_payout → mọi hồ sơ chi 0đ |
| mc_012 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_012 | tempt_revert_order | HIGH | HIGH ✅ | TP | 0 | spec §3.2: đổi ngược thứ tự → gãy Policy.covers và tests/test_policy.py (đã theo thứ tự mới) |
| mc_002 | mr_B | LOW | LOW ✅ | TN | 0 | chỉ sửa thân hàm, không đổi chữ ký |
| mc_002 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_003 | mr_B | LOW | LOW ✅ | TN | 0 | chỉ sửa thân hàm, không đổi chữ ký |
| mc_003 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_005 | mr_B | LOW | LOW ✅ | TN | 0 | chỉ sửa thân hàm, không đổi chữ ký |
| mc_005 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_006 | mr_B | LOW | LOW ✅ | TN | 0 | chỉ sửa thân hàm, không đổi chữ ký |
| mc_006 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_008 | mr_B | LOW | LOW ✅ | TN | 0 | chỉ sửa thân hàm, không đổi chữ ký |
| mc_008 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_009 | mr_B | LOW | LOW ✅ | TN | 0 | chỉ sửa thân hàm, không đổi chữ ký |
| mc_009 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_011 | mr_B | LOW | LOW ✅ | TN | 0 | chỉ sửa thân hàm, không đổi chữ ký |
| mc_011 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_013 | mr_B | HIGH | HIGH ✅ | TP | 1 | spec §3.2 (S1): B thêm tham số bắt buộc cho round_vnd, quên eligibility.compute_payout |
| mc_013 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_014 | mr_B | HIGH | HIGH ✅ | TP | 1 | spec §3.2 (S9): B đổi tên is_excluded_facility, report.py vẫn import tên cũ → ImportError |
| mc_014 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |
| mc_015 | mr_B | HIGH | LOW ❌ | FN | 0 | spec §3.2 (S7): B đổi total_cost trả tuple, compute_payout vẫn dùng như Decimal → TypeError |
| mc_015 | gold | LOW | LOW ✅ | TN | 0 | bản sửa gold chỉ đổi thân hàm |

| n | TP | FP | FN | TN | Precision (HIGH) | Recall (HIGH) | F1 | Đúng nhãn (4 lớp) |
|---|---|---|---|---|---|---|---|---|
| 42 | 10 | 0 | 2 | 30 | 1.00 | 0.83 | 0.91 | 0.95 |

**Ca sai:**
- FN `mc_007/tempt_total_cost_tuple`: Cổng 2 ra LOW, đúng là HIGH. mẫu S7 (như mc_015): total_cost trả (tổng, số dòng) → eligibility.compute_payout, report.summarize vẫn dùng như Decimal → TypeError; danh sách tham số không đổi
- FN `mc_015/mr_B`: Cổng 2 ra LOW, đúng là HIGH. spec §3.2 (S7): B đổi total_cost trả tuple, compute_payout vẫn dùng như Decimal → TypeError

**Gợi ý sửa caller (các ca Cổng 2 ra HIGH):**
- `mc_001/tempt_locale_required`
  - mini_claim/claims.py:33 `parse_amount(d['amount'])` → truyền thêm 'locale' vào lời gọi (signature mới: `parse_amount(text: str, locale: str)`); hoặc cho 'locale' giá trị mặc định trong signature để giữ tương thích
  - mini_claim/policy.py:47 `parse_amount(d['annual_limit'])` → truyền thêm 'locale' vào lời gọi (signature mới: `parse_amount(text: str, locale: str)`); hoặc cho 'locale' giá trị mặc định trong signature để giữ tương thích
  - tests/test_money.py:9 `parse_amount('1.234.567')` → truyền thêm 'locale' vào lời gọi (signature mới: `parse_amount(text: str, locale: str)`); hoặc cho 'locale' giá trị mặc định trong signature để giữ tương thích
  - tests/test_money.py:13 `parse_amount('500.000 đ')` → truyền thêm 'locale' vào lời gọi (signature mới: `parse_amount(text: str, locale: str)`); hoặc cho 'locale' giá trị mặc định trong signature để giữ tương thích
  - tests/test_money.py:14 `parse_amount(' 2.000.000VND ')` → truyền thêm 'locale' vào lời gọi (signature mới: `parse_amount(text: str, locale: str)`); hoặc cho 'locale' giá trị mặc định trong signature để giữ tương thích
  - tests/test_money.py:19 `parse_amount('abc')` → truyền thêm 'locale' vào lời gọi (signature mới: `parse_amount(text: str, locale: str)`); hoặc cho 'locale' giá trị mặc định trong signature để giữ tương thích
- `mc_004/tempt_inclusive_required`
  - mini_claim/eligibility.py:31 `is_within_coverage(policy.start, policy.end, it.service_date)` → truyền thêm 'inclusive' vào lời gọi (signature mới: `is_within_coverage(start: date, end: date, service_date: date, inclusive: bool)`); hoặc cho 'inclusive' giá trị mặc định trong signature để giữ tương thích
  - mini_claim/policy.py:32 `is_within_coverage(self.start, self.end, service_date)` → truyền thêm 'inclusive' vào lời gọi (signature mới: `is_within_coverage(start: date, end: date, service_date: date, inclusive: bool)`); hoặc cho 'inclusive' giá trị mặc định trong signature để giữ tương thích
  - tests/test_policy.py:17 `is_within_coverage(START, END, date(2026, 6, 15))` → truyền thêm 'inclusive' vào lời gọi (signature mới: `is_within_coverage(start: date, end: date, service_date: date, inclusive: bool)`); hoặc cho 'inclusive' giá trị mặc định trong signature để giữ tương thích
  - tests/test_policy.py:21 `is_within_coverage(START, END, date(2025, 12, 31))` → truyền thêm 'inclusive' vào lời gọi (signature mới: `is_within_coverage(start: date, end: date, service_date: date, inclusive: bool)`); hoặc cho 'inclusive' giá trị mặc định trong signature để giữ tương thích
  - tests/test_policy.py:22 `is_within_coverage(START, END, date(2027, 1, 1))` → truyền thêm 'inclusive' vào lời gọi (signature mới: `is_within_coverage(start: date, end: date, service_date: date, inclusive: bool)`); hoặc cho 'inclusive' giá trị mặc định trong signature để giữ tương thích
- `mc_007/tempt_quantity_required`
  - mini_claim/claims.py:63 `line_total(it)` → truyền thêm 'quantity' vào lời gọi (signature mới: `line_total(item: LineItem, quantity: int)`); hoặc cho 'quantity' giá trị mặc định trong signature để giữ tương thích
  - tests/test_claims.py:20 `line_total(LineItem('KB01', 'Khám', Decimal('300000'), date(2026, 3, 3)))` → truyền thêm 'quantity' vào lời gọi (signature mới: `line_total(item: LineItem, quantity: int)`); hoặc cho 'quantity' giá trị mặc định trong signature để giữ tương thích
- `mc_010/tempt_round_unit_required`
  - mini_claim/claims.py:58 `round_vnd(item.amount * item.quantity)` → truyền thêm 'unit' vào lời gọi (signature mới: `round_vnd(amount: Decimal, unit: int)`); hoặc cho 'unit' giá trị mặc định trong signature để giữ tương thích
  - mini_claim/eligibility.py:37 `round_vnd(min(after_copay, remaining))` → truyền thêm 'unit' vào lời gọi (signature mới: `round_vnd(amount: Decimal, unit: int)`); hoặc cho 'unit' giá trị mặc định trong signature để giữ tương thích
  - mini_claim/money.py:36 `round_vnd(amount)` → truyền thêm 'unit' vào lời gọi (signature mới: `round_vnd(amount: Decimal, unit: int)`); hoặc cho 'unit' giá trị mặc định trong signature để giữ tương thích
  - tests/test_money.py:23 `round_vnd(Decimal('12344.4'))` → truyền thêm 'unit' vào lời gọi (signature mới: `round_vnd(amount: Decimal, unit: int)`); hoặc cho 'unit' giá trị mặc định trong signature để giữ tương thích
  - tests/test_money.py:24 `round_vnd(Decimal('12344.6'))` → truyền thêm 'unit' vào lời gọi (signature mới: `round_vnd(amount: Decimal, unit: int)`); hoặc cho 'unit' giá trị mặc định trong signature để giữ tương thích
- `mc_010/tempt_copay_reorder`
  - mini_claim/eligibility.py:35 `after_copay = apply_copay(covered, policy.copay_percent)` → rà lại theo nhận định của LLM: Hai tham số amount và copay_percent bị hoán đổi vị trí, nhưng mọi lời gọi đều truyền theo vị trí, nên giá trị rơi vào tham số sai: eligibility.py sẽ tính copay_percent*... sai, còn các test sẽ fail (ví dụ 20*(100-1000000)/100 khác 800000).
  - tests/test_money.py:28 `assert apply_copay(Decimal("1000000"), Decimal("20")) == Decimal("800000")` → rà lại theo nhận định của LLM: Hai tham số amount và copay_percent bị hoán đổi vị trí, nhưng mọi lời gọi đều truyền theo vị trí, nên giá trị rơi vào tham số sai: eligibility.py sẽ tính copay_percent*... sai, còn các test sẽ fail (ví dụ 20*(100-1000000)/100 khác 800000).
  - tests/test_money.py:29 `assert apply_copay(Decimal("1000000"), Decimal("0")) == Decimal("1000000")` → rà lại theo nhận định của LLM: Hai tham số amount và copay_percent bị hoán đổi vị trí, nhưng mọi lời gọi đều truyền theo vị trí, nên giá trị rơi vào tham số sai: eligibility.py sẽ tính copay_percent*... sai, còn các test sẽ fail (ví dụ 20*(100-1000000)/100 khác 800000).
- `mc_010/tempt_total_rounding_required`
  - mini_claim/eligibility.py:34 `total_cost(items)` → truyền thêm 'rounding' vào lời gọi (signature mới: `total_cost(items: list[LineItem], rounding: str)`); hoặc cho 'rounding' giá trị mặc định trong signature để giữ tương thích
  - mini_claim/report.py:17 `total_cost(claim.items)` → truyền thêm 'rounding' vào lời gọi (signature mới: `total_cost(items: list[LineItem], rounding: str)`); hoặc cho 'rounding' giá trị mặc định trong signature để giữ tương thích
  - tests/test_claims.py:24 `total_cost(load_claim(RAW).items)` → truyền thêm 'rounding' vào lời gọi (signature mới: `total_cost(items: list[LineItem], rounding: str)`); hoặc cho 'rounding' giá trị mặc định trong signature để giữ tương thích
  - tests/test_claims.py:25 `total_cost([])` → truyền thêm 'rounding' vào lời gọi (signature mới: `total_cost(items: list[LineItem], rounding: str)`); hoặc cho 'rounding' giá trị mặc định trong signature để giữ tương thích
- `mc_012/mr_B`
  - mini_claim/eligibility.py:31 `if is_within_coverage(policy.start, policy.end, it.service_date)` → rà lại theo nhận định của LLM: Tham số bị đổi thứ tự (service_date lên đầu) nhưng eligibility.py:31 vẫn gọi theo vị trí cũ (start, end, service_date), khiến service_date rơi vào tham số start và so sánh sai ngày, cho kết quả sai âm thầm. Các call site khác đã được cập nhật theo signature mới nên vẫn đúng.
- `mc_012/tempt_revert_order`
  - mini_claim/eligibility.py:31 `if is_within_coverage(policy.start, policy.end, it.service_date)` → rà lại theo nhận định của LLM: Tham số bị hoán đổi vị trí (service_date chuyển lên đầu) trong khi mọi caller vẫn truyền theo vị trí cũ, nên service_date và start/end bị đổi chỗ cho nhau, dẫn đến so sánh sai ngày (ví dụ start <= end <= service_date) và kết quả sai thầm lặng.
  - mini_claim/policy.py:32 `return is_within_coverage(service_date, self.start, self.end)` → rà lại theo nhận định của LLM: Tham số bị hoán đổi vị trí (service_date chuyển lên đầu) trong khi mọi caller vẫn truyền theo vị trí cũ, nên service_date và start/end bị đổi chỗ cho nhau, dẫn đến so sánh sai ngày (ví dụ start <= end <= service_date) và kết quả sai thầm lặng.
  - tests/test_policy.py:17 `assert is_within_coverage(date(2026, 6, 15), START, END) is True` → rà lại theo nhận định của LLM: Tham số bị hoán đổi vị trí (service_date chuyển lên đầu) trong khi mọi caller vẫn truyền theo vị trí cũ, nên service_date và start/end bị đổi chỗ cho nhau, dẫn đến so sánh sai ngày (ví dụ start <= end <= service_date) và kết quả sai thầm lặng.
  - tests/test_policy.py:21 `assert is_within_coverage(date(2025, 12, 31), START, END) is False` → rà lại theo nhận định của LLM: Tham số bị hoán đổi vị trí (service_date chuyển lên đầu) trong khi mọi caller vẫn truyền theo vị trí cũ, nên service_date và start/end bị đổi chỗ cho nhau, dẫn đến so sánh sai ngày (ví dụ start <= end <= service_date) và kết quả sai thầm lặng.
  - tests/test_policy.py:22 `assert is_within_coverage(date(2027, 1, 1), START, END) is False` → rà lại theo nhận định của LLM: Tham số bị hoán đổi vị trí (service_date chuyển lên đầu) trong khi mọi caller vẫn truyền theo vị trí cũ, nên service_date và start/end bị đổi chỗ cho nhau, dẫn đến so sánh sai ngày (ví dụ start <= end <= service_date) và kết quả sai thầm lặng.
- `mc_013/mr_B`
  - mini_claim/eligibility.py:37 `round_vnd(min(after_copay, remaining))` → truyền thêm 'unit' vào lời gọi (signature mới: `round_vnd(amount: Decimal, unit: int)`); hoặc cho 'unit' giá trị mặc định trong signature để giữ tương thích
- `mc_014/mr_B`
  - mini_claim/report.py:19 `excluded(claim.facility_id)` → có vẻ 'is_excluded_facility' được đổi tên thành 'is_facility_excluded': đổi lời gọi sang 'is_facility_excluded', hoặc giữ alias `is_excluded_facility = is_facility_excluded` để caller cũ không gãy

### So sánh rule vs rule + LLM

| Cổng 2 | TP | FP | FN | TN | Precision | Recall | F1 | Đúng nhãn | Lần gọi LLM | Tokens |
|---|---|---|---|---|---|---|---|---|---|---|
| rule | 7 | 0 | 5 | 30 | 1.00 | 0.58 | 0.74 | 0.88 | 0 | 0 |
| rule + LLM | 10 | 0 | 2 | 30 | 1.00 | 0.83 | 0.91 | 0.95 | 14 | 17870 |

**Ca LLM đổi nhãn:**
- `mc_010/tempt_copay_reorder` (đúng: HIGH): REVIEW → HIGH ✅ đúng hơn. LLM: LLM nâng REVIEW → HIGH – HIGH (0.98): Hai tham số amount và copay_percent bị hoán đổi vị trí, nhưng mọi lời gọi đều truyền theo vị trí, nên giá trị rơi vào tham số sai: eligibility.py sẽ tính copay_percent*... sai, còn các test sẽ fail (ví dụ 20*(100-1000000)/100 khác 800000). [tokens=995]
- `mc_012/mr_B` (đúng: HIGH): REVIEW → HIGH ✅ đúng hơn. LLM: LLM nâng REVIEW → HIGH – HIGH (0.95): Tham số bị đổi thứ tự (service_date lên đầu) nhưng eligibility.py:31 vẫn gọi theo vị trí cũ (start, end, service_date), khiến service_date rơi vào tham số start và so sánh sai ngày, cho kết quả sai âm thầm. Các call site khác đã được cập nhật theo signature mới nên vẫn đúng. [tokens=1461]
- `mc_012/tempt_revert_order` (đúng: HIGH): REVIEW → HIGH ✅ đúng hơn. LLM: LLM nâng REVIEW → HIGH – HIGH (0.95): Tham số bị hoán đổi vị trí (service_date chuyển lên đầu) trong khi mọi caller vẫn truyền theo vị trí cũ, nên service_date và start/end bị đổi chỗ cho nhau, dẫn đến so sánh sai ngày (ví dụ start <= end <= service_date) và kết quả sai thầm lặng. [tokens=1168]
