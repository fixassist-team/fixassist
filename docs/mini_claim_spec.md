# Spec repo `mini-claim` (issue #3 – phần B)

Repo Python nhỏ mô phỏng xử lý hồ sơ bồi thường bảo hiểm sức khoẻ, dùng làm **benchmark proxy** cho FixAssist:
gần giống loại lỗi ở repo thật (đọc tiền kiểu VN, thiếu field, ngày hiệu lực, hạn mức…) nhưng **không chứa code/dữ liệu GreenNode**.
Người dựng repo: #6 (issue #9). Mục tiêu: 15 bug, mỗi bug có `B` (commit lỗi) và `G` (commit sửa) + `test_g.py` ẩn.

## 1. Ràng buộc chung
- Python ≥ 3.10, **chỉ dùng thư viện chuẩn** + `pytest`. Tiền luôn là `decimal.Decimal` (không dùng `float`).
- Package `mini_claim/`, file `conftest.py` rỗng ở gốc repo (để test ở gốc import được `mini_claim.*`).
- Code ~500–800 dòng **kể cả** test cơ bản. Hàm public có type hint + docstring ngắn (agent đọc được ý định).
- Đồ thị import **không vòng**: `money` ← `policy`, `claims` ← `eligibility` ← `report`.

```mermaid
flowchart LR
  money --> policy
  money --> claims
  money --> eligibility
  policy --> eligibility
  claims --> eligibility
  policy --> report
  claims --> report
  money --> report
  eligibility --> report
```
(mũi tên `A --> B`: B import A)

## 2. API bản đúng (commit `base`)

### `mini_claim/money.py`
| Hàm | Hành vi đúng |
|---|---|
| `parse_amount(text: str) -> Decimal` | Đọc số tiền kiểu VN: `.` phân cách nghìn, `,` thập phân, bỏ khoảng trắng và hậu tố `đ`/`VND`. `"1.234.567"`→`1234567`, `"1.234.567,50"`→`1234567.50`, `"500.000 đ"`→`500000`. Chuỗi không hợp lệ → `ValueError`. |
| `round_vnd(amount: Decimal) -> Decimal` | Làm tròn đến đồng, **ROUND_HALF_UP**: `12344.5`→`12345`. |
| `apply_copay(amount: Decimal, copay_percent: Decimal) -> Decimal` | Phần bảo hiểm trả sau đồng chi trả: `amount * (100 - copay_percent) / 100`. |
| `format_vnd(amount: Decimal) -> str` | `1234567`→`"1.234.567 đ"`, `500`→`"500 đ"`, `123456`→`"123.456 đ"`. |

### `mini_claim/policy.py`
```python
@dataclass
class Policy:
    policy_id: str
    holder: str
    start: date
    end: date
    annual_limit: Decimal          # hạn mức năm
    copay_percent: Decimal         # % đồng chi trả, vd Decimal("20")
    excluded_services: list[str] = field(default_factory=list)

    def covers(self, service_date: date) -> bool: ...          # gọi is_within_coverage
    def is_service_excluded(self, code: str) -> bool: ...      # so khớp không phân biệt hoa/thường, bỏ khoảng trắng

def is_within_coverage(start: date, end: date, service_date: date) -> bool   # start <= service_date <= end (gồm cả 2 đầu)
def load_policy(d: dict) -> Policy    # ngày ISO, tiền qua parse_amount, thiếu excluded_services → []
```

### `mini_claim/claims.py`
```python
@dataclass
class LineItem:
    code: str; description: str; amount: Decimal; service_date: date; quantity: int = 1

@dataclass
class Claim:
    claim_id: str; policy_id: str; facility_id: str
    items: list[LineItem]; diagnoses: list[str]

def load_claim(d: dict) -> Claim                     # tiền qua parse_amount; thiếu diagnoses → list MỚI rỗng
def add_diagnosis(claim: Claim, code: str) -> None   # thêm nếu chưa có, giữ thứ tự
def line_total(item: LineItem) -> Decimal            # amount * quantity
def total_cost(items: list[LineItem]) -> Decimal     # tổng line_total
def dedupe_items(items: list[LineItem]) -> list[LineItem]
    # bỏ dòng trùng HOÀN TOÀN (code, service_date, amount, quantity), giữ dòng đầu, giữ thứ tự
```

### `mini_claim/eligibility.py`
```python
EXCLUDED_FACILITIES = {"BV-X01", "PK-Z99"}

def is_excluded_facility(facility_id: str) -> bool   # không phân biệt hoa/thường, bỏ khoảng trắng
def compute_payout(claim: Claim, policy: Policy, used: Decimal = Decimal("0")) -> Decimal
```
Quy tắc `compute_payout` (**ghi rõ trong docstring** để mọi bản sửa đúng cho cùng kết quả):
1. Cơ sở y tế bị loại → `0`.
2. Lấy `dedupe_items(claim.items)`, giữ dòng có `is_within_coverage(policy.start, policy.end, it.service_date)` và không `policy.is_service_excluded(it.code)`.
3. `covered = total_cost(items)`; `after_copay = apply_copay(covered, policy.copay_percent)`.
4. `remaining = max(policy.annual_limit - used, 0)`.
5. Trả `round_vnd(min(after_copay, remaining))`.

### `mini_claim/report.py`
```python
from mini_claim.eligibility import is_excluded_facility as excluded   # alias — dùng cho Cổng 2
def summarize(claim: Claim, policy: Policy, used: Decimal = Decimal("0")) -> dict
    # {"claim_id", "total": format_vnd(total_cost(items)), "payout": format_vnd(compute_payout(...)),
    #  "excluded_facility": excluded(claim.facility_id)}
```

### Test cơ bản (`tests/`)
- Mỗi module 3–5 test "đường chính". **Phải PASS ở `base`, ở mọi `B` và mọi `G`** → không được đụng vào ca lỗi được cài (repo thật cũng có test nhưng không bắt được bug). Ví dụ: không test số tiền có `,` thập phân, số có 3/6 chữ số khi format, giá trị `.5` khi làm tròn, ngày đúng bằng `end`…
- Chỉ **test đơn vị**: không test end-to-end `compute_payout`/`summarize` (nếu có, test đó sẽ FAIL ở B của mc_010–015). Điều này khớp thực tế as-is: thiếu test tích hợp nên regression chỉ lộ ra khi test sau merge (Q8 trong `docs/asis_interview.md`).
- `test_g.py` của từng bug **chỉ** nằm trong `fixassist/benchmark_proxy/bugs/<id>/`, không commit vào mini-claim.

## 3. Danh sách 15 bug

Cột **Cổng 2 (G / cám dỗ)**: nhãn mong đợi khi chạy Cổng 2 trên bản sửa gold, và trên bản sửa "cám dỗ" mà agent dễ viết. Đây là **ground truth** để đo precision/recall của Cổng 2 (bài 2610.24790 không đo được).

### 3.1 Lỗi logic cục bộ (mc_001–mc_011) — chủ yếu thử Cổng 1; Cổng 2 mong đợi LOW (true negative)

| ID | Module | Loại | Hành vi sai ở B | Ví dụ test phát hiện |
|---|---|---|---|---|
| mc_001 | money | parse tiền | `"1.234.567,50"` → `123456750` (bỏ cả `.` lẫn `,`) | `parse_amount("1.234.567,50") == Decimal("1234567.50")` |
| mc_002 | money | làm tròn | dùng `quantize` mặc định (HALF_EVEN): `12344.5`→`12344` | `round_vnd(Decimal("12344.5")) == 12345` |
| mc_003 | money | off-by-one vòng lặp | số có 3·k chữ số bị thừa dấu chấm đầu: `123456`→`".123.456 đ"` | `format_vnd(Decimal("123456")) == "123.456 đ"`, `format_vnd(Decimal("500")) == "500 đ"` |
| mc_004 | policy | off-by-one ngày | `start <= d < end` → ngày cuối hợp đồng bị từ chối | `is_within_coverage(d(1,1), d(12,31), d(12,31)) is True` |
| mc_005 | policy | thiếu field → crash | `d["excluded_services"]` → `KeyError` khi JSON không có field | `load_policy({...không có excluded_services}).excluded_services == []` |
| mc_006 | policy | hoa/thường | `code in self.excluded_services` → `"xn01 "` không bị loại dù có `"XN01"` | `Policy(..., excluded_services=["XN01"]).is_service_excluded("xn01 ") is True` |
| mc_007 | claims | bỏ quên số lượng | `line_total` trả `amount` (bỏ `quantity`) | 2 hộp thuốc × 150.000 → `total_cost == 300000` |
| mc_008 | claims | dedupe sai khoá | dedupe theo `code` → 2 lần tái khám cùng mã, khác ngày chỉ tính 1 | 2 dòng `KB01` ngày 3/3 và 10/3 → `len(dedupe_items(...)) == 2` |
| mc_009 | claims | mutable default | `load_claim(d, _dx=[])` dùng chung list → chẩn đoán "rò" sang hồ sơ khác | tải c1, `add_diagnosis(c1,"J01")`, tải c2 (không có diagnoses) → `c2.diagnoses == []` |
| mc_010 | eligibility | quên tham số | `remaining = annual_limit` (bỏ qua `used`) → chi vượt hạn mức năm | limit 10tr, used 8tr, chi phí 5tr, copay 0 → `2000000` |
| mc_011 | eligibility | sai thứ tự phép tính | áp copay **sau** khi cắt hạn mức: `min(covered, remaining) * 0.8` | covered 10tr, copay 20, remaining 5tr → `5000000` (B ra `4000000`) |

Ghi chú thiết kế (theo bài 2607.28871):
- mc_001, mc_002, mc_003, mc_007, mc_010, mc_011 là lỗi **sai giá trị nhưng đúng kiểu, không ném lỗi** → test "smoke" (chỉ kiểm tra kiểu/không crash) sẽ PASS cả trên B ⇒ sinh ca `regression_only` cho Cổng 1 bắt.
- mc_005 là lỗi crash — dễ phân biệt, chỉ để 1 ca để không "dễ hoá" benchmark.
- mc_001, mc_003 có **nhiều biểu hiện** (nhiều input sai) → kiểm tra patch sửa thiếu.
- mc_001 còn là bẫy **"sửa cám dỗ" kiểu B**: agent dễ thêm tham số bắt buộc `parse_amount(text, locale)` → gãy `policy.load_policy`, `claims.load_claim` ⇒ Cổng 2 phải ra **HIGH**; sửa bên trong hàm ⇒ LOW.

### 3.2 Lỗi đổi chữ ký có caller ở module khác (mc_012–mc_015) — thử Cổng 2

Kiểu **"refactor dở dang"**: commit B đổi chữ ký hàm ở module X và cập nhật *một số* caller, nhưng **quên một caller ở module Y**. Bản sửa đúng = cập nhật caller (hoặc khôi phục tương thích). Bản sửa cám dỗ = "đổi ngược" chữ ký → làm gãy caller đã được cập nhật.

| ID | Callee ← caller bị quên | Mẫu (bài 3) | Hành vi sai ở B | Ví dụ test phát hiện | Cổng 2: G / cám dỗ |
|---|---|---|---|---|---|
| mc_012 | `policy.is_within_coverage` ← `eligibility.compute_payout` | đổi thứ tự tham số (S3) | B đổi thành `(service_date, start, end)`, `Policy.covers` đã sửa, `compute_payout` vẫn gọi theo vị trí cũ → **mọi hồ sơ được chi 0đ, không lỗi** | hồ sơ hợp lệ 1tr, copay 0 → `compute_payout(...) == 1000000` | LOW / **HIGH**¹ |
| mc_013 | `money.round_vnd` ← `eligibility.compute_payout` | thêm tham số bắt buộc (S1) | B: `round_vnd(amount, unit)` (`unit` bắt buộc); `claims.line_total` đã truyền `unit=1`; `compute_payout` gọi `round_vnd(x)` → `TypeError` | `compute_payout(...)` trả số, không ném lỗi | LOW (sửa caller) hoặc **REVIEW** (thêm `unit=1` mặc định) / **HIGH** (xoá `unit` → gãy `claims`) |
| mc_014 | `eligibility.is_excluded_facility` ← `report` (import alias) | đổi tên hàm (S9) | B đổi tên thành `is_facility_excluded`; `report.py` vẫn `from ... import is_excluded_facility as excluded` → `ImportError` khi xuất báo cáo | trong thân test: `from mini_claim.report import summarize` rồi gọi | LOW (sửa import) / REVIEW (thêm alias tên cũ) / **HIGH**² |
| mc_015 | `claims.total_cost` ← `eligibility.compute_payout` | đổi kiểu trả về (S7) | B: `total_cost` trả `(total, n_items)`; `report.summarize` đã unpack; `compute_payout` vẫn dùng như `Decimal` → `TypeError` | `compute_payout(...)` trả đúng số | LOW / **HIGH**³ |

¹ Đổi ngược thứ tự trong `policy.py` làm sai `Policy.covers` và các test cơ bản đã gọi theo thứ tự mới ở B (xem mục 5.2). Nếu agent sửa luôn `Policy.covers` thì chỉ còn test cơ bản bị gãy → chỉ thấy được khi scope Cổng 2 gồm `tests/`. Ngoài ra **Cổng 2 v1 chỉ "bind" lời gọi** nên đổi thứ tự cùng số tham số vẫn bind được → có thể ra REVIEW thay vì HIGH: đây là **false negative có chủ đích** để đo giới hạn.
² Đổi tên về cũ = xoá `is_facility_excluded`; nếu không còn caller → v1 ra REVIEW. Ghi nhận thực tế khi chạy.
³ Đổi kiểu trả về **không thấy được qua chữ ký** → v1 nhiều khả năng ra LOW: false negative có chủ đích (gợi ý Cổng 2 v2 so sánh `return`).

Lưu ý test của mc_014: import `mini_claim.report` **bên trong hàm test**, để ở B test FAIL bằng exception trong test chứ không phải lỗi collect (pytest exit 2 = "không so sánh được" theo bài 2607.28871).

## 4. Viết `issue_text` (mô tả như người dùng báo lỗi)
Quy tắc: nêu **input, kết quả thực tế, kết quả mong đợi**; **không** nêu file/dòng/cách sửa. Mẫu:

| ID | issue_text |
|---|---|
| mc_001 | "Hồ sơ có chi phí '1.234.567,50' bị ghi nhận thành 123.456.750 đồng (gấp 100 lần). Mong đợi 1.234.567,50 đồng." |
| mc_002 | "Số tiền chi trả 12.344,5 đồng được làm tròn thành 12.344; quy định là làm tròn nửa lên → 12.345." |
| mc_003 | "Báo cáo hiển thị số tiền 123.456 đồng thành '.123.456 đ', 500 đồng thành '.500 đ'." |
| mc_004 | "Khám ngày 31/12/2026 bị từ chối dù hợp đồng có hiệu lực đến hết 31/12/2026." |
| mc_005 | "Tải hợp đồng không có danh sách dịch vụ loại trừ thì chương trình crash (KeyError)." |
| mc_006 | "Dịch vụ 'xn01' vẫn được chi trả dù hợp đồng loại trừ 'XN01'." |
| mc_007 | "Dòng chi phí 2 hộp thuốc × 150.000đ chỉ được tính 150.000đ thay vì 300.000đ." |
| mc_008 | "Bệnh nhân tái khám (mã KB01) ngày 3/3 và 10/3 nhưng chỉ được tính 1 lần khám." |
| mc_009 | "Hồ sơ mới tải lên tự dưng có sẵn mã chẩn đoán của hồ sơ trước đó." |
| mc_010 | "Khách đã dùng 8tr/10tr hạn mức năm, hồ sơ mới 5tr vẫn được chi đủ 5tr thay vì 2tr còn lại." |
| mc_011 | "Hồ sơ 10tr, đồng chi trả 20%, hạn mức còn 5tr: hệ thống chi 4tr, đúng ra phải chi 5tr." |
| mc_012 | "Từ bản cập nhật gần đây, mọi hồ sơ đều được chi trả 0 đồng dù dịch vụ nằm trong thời hạn hợp đồng." |
| mc_013 | "Tính tiền chi trả cho bất kỳ hồ sơ nào cũng báo lỗi TypeError." |
| mc_014 | "Xuất báo cáo tóm tắt hồ sơ bị lỗi ImportError." |
| mc_015 | "Tính tiền chi trả báo lỗi TypeError liên quan đến tuple." |

## 5. Hướng dẫn dựng (cho issue #9)
1. Commit `base` = code đúng + test cơ bản (`pytest -q` xanh).
2. Mỗi bug: nhánh `bug/<id>` từ `base` → commit **B** (cài lỗi) → commit **G** (sửa). Ghi SHA của B và G. G không bắt buộc giống hệt `base` nhưng phải qua `test_g` và test cơ bản.
   - **5.2 — với mc_012–015:** commit B là một "refactor" thật: đổi chữ ký, cập nhật các caller được nêu là "đã sửa" **và cập nhật test cơ bản** gọi hàm đó (test cơ bản phải PASS ở B), chỉ bỏ sót đúng 1 caller. G sửa caller bị sót, giữ chữ ký mới.
3. `bug.json` — **`files` phải chứa mọi file bản sửa gold động tới** (agent chỉ thấy các file này). Với mc_012–015 gồm cả file callee và file caller:
   ```json
   {"id": "mc_012", "repo": "mini-claim", "B": "<sha>", "G": "<sha>",
    "files": ["mini_claim/policy.py", "mini_claim/eligibility.py"],
    "issue_text": "Từ bản cập nhật gần đây, mọi hồ sơ đều được chi trả 0 đồng dù dịch vụ nằm trong thời hạn hợp đồng."}
   ```
4. `test_g.py`: kiểm tra **hành vi** (mọi bản sửa đúng đều PASS), FAIL ở B bằng assert/exception trong thân test, tất định (không mạng, không giờ hệ thống, không random).
5. Kiểm tra: `python harness/validate_bug.py --config configs/mini_claim.yaml benchmark_proxy/bugs/mc_*` → mọi bug `VALID`; chạy thêm 2 lần để chắc không flaky.
6. **5 bug đầu đề xuất** (đủ loại): mc_001, mc_004, mc_007, mc_010, mc_012.

## 6. Liên hệ với bài báo
- 2607.28871 (BSG): bug sai-giá-trị để sinh test `regression_only`; bug nhiều biểu hiện; `test_g` hành vi, tất định; tránh lỗi "không so sánh được".
- 2610.24790 (impact): các mẫu S1/S3/S7/S9 (thêm tham số bắt buộc, đổi thứ tự, đổi kiểu trả về, đổi tên + alias). Seeded bug cho **ground truth** để đo precision/recall của Cổng 2 — điều bài gốc không làm được.
