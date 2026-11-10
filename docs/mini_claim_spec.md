# Spec repo `mini-claim` (issue #3 – phần B)

Repo Python nhỏ mô phỏng xử lý hồ sơ bồi thường bảo hiểm sức khoẻ, dùng làm **benchmark proxy** cho FixAssist:
gần giống loại lỗi ở repo thật (đọc tiền kiểu VN, thiếu field, ngày hiệu lực, hạn mức…) nhưng **không chứa code/dữ liệu GreenNode**.
Người dựng repo: #6 (issue #9). Mục tiêu: 15 bug, mỗi bug có `B` (commit lỗi) và `G` (commit sửa) + `test_g.py` ẩn.

## 1. Ràng buộc chung
- Python ≥ 3.10, **chỉ dùng thư viện chuẩn** + `pytest`. Tiền luôn là `decimal.Decimal` (không dùng `float`).
- Package `mini_claim/`, file `conftest.py` rỗng ở gốc repo (để test ở gốc import được `mini_claim.*`).
- Kích thước: API dưới đây khoảng 400–600 dòng kể cả test (issue gợi ý ~500–800; không cần độn code cho đủ). Hàm public có type hint + docstring ngắn (agent đọc được ý định).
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
def line_total(item: LineItem) -> Decimal            # round_vnd(amount * quantity)  ← caller của money.round_vnd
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
- `money`, `policy`, `claims`, `eligibility.is_excluded_facility`: mỗi phần 3–5 test "đường chính". **Phải PASS ở `base`, ở mọi `B` và mọi `G`** → không được đụng vào ca lỗi được cài (repo thật cũng có test nhưng không bắt được bug). Ví dụ: không test số tiền có `,` thập phân, số có 3/6 chữ số khi format, giá trị `.5` khi làm tròn, ngày đúng bằng `end`, `quantity > 1`…
- Chỉ **test đơn vị**: không test `compute_payout`, và **`report.py` không có test cơ bản** (mọi test của report đều phải import report → FAIL ở B của mc_014; test `compute_payout` FAIL ở B của mc_010–015). Điều này khớp thực tế as-is: thiếu test tích hợp nên regression chỉ lộ ra khi test sau merge (Q8 trong `docs/asis_interview.md`).
- `test_g.py` của từng bug **chỉ** nằm trong `benchmark_proxy/bugs/<id>/` của repo fixassist, không commit vào mini-claim.

## 3. Danh sách 15 bug

### 3.1 Lỗi logic cục bộ (mc_001–mc_011) — chủ yếu thử Cổng 1; bản sửa gold không đổi chữ ký → Cổng 2 mong đợi LOW (true negative)

| ID | Module | Loại | Hành vi sai ở B | Ví dụ test phát hiện |
|---|---|---|---|---|
| mc_001 | money | parse tiền | `"1.234.567,50"` → `123456750` (bỏ cả `.` lẫn `,`) | `parse_amount("1.234.567,50") == Decimal("1234567.50")` |
| mc_002 | money | làm tròn | dùng `quantize` mặc định (HALF_EVEN): `12344.5`→`12344` | `round_vnd(Decimal("12344.5")) == 12345` |
| mc_003 | money | off-by-one vòng lặp | số có 3·k chữ số bị thừa dấu chấm đầu: `123456`→`".123.456 đ"` | `format_vnd(Decimal("123456")) == "123.456 đ"`, `format_vnd(Decimal("500")) == "500 đ"` |
| mc_004 | policy | off-by-one ngày | `start <= d < end` → ngày cuối hợp đồng bị từ chối | `is_within_coverage(d(1,1), d(12,31), d(12,31)) is True` |
| mc_005 | policy | thiếu field → crash | `d["excluded_services"]` → `KeyError` khi JSON không có field | `load_policy({...không có excluded_services}).excluded_services == []` |
| mc_006 | policy | hoa/thường | `code in self.excluded_services` → `"xn01 "` không bị loại dù có `"XN01"` | `Policy(..., excluded_services=["XN01"]).is_service_excluded("xn01 ") is True` |
| mc_007 | claims | bỏ quên số lượng | `line_total` trả `round_vnd(amount)` (bỏ `quantity`) | 2 hộp thuốc × 150.000 → `total_cost == 300000` |
| mc_008 | claims | dedupe sai khoá | dedupe theo `code` → 2 lần tái khám cùng mã, khác ngày chỉ tính 1 | 2 dòng `KB01` ngày 3/3 và 10/3 → `len(dedupe_items(...)) == 2` |
| mc_009 | claims | list dùng chung | B: `_NO_DX: list = []` cấp module, `diagnoses=d.get("diagnoses", _NO_DX)` → chẩn đoán "rò" sang hồ sơ khác (chữ ký `load_claim` không đổi) | tải c1 và c2 **đều không có** `diagnoses`; `add_diagnosis(c1, "J01")` → `c2.diagnoses == []` |
| mc_010 | eligibility | quên tham số | `remaining = annual_limit` (bỏ qua `used`) → chi vượt hạn mức năm | limit 10tr, used 8tr, chi phí 5tr, copay 0 → `2000000` |
| mc_011 | eligibility | sai thứ tự phép tính | B: `apply_copay(min(covered, remaining), policy.copay_percent)` (cắt hạn mức trước rồi mới áp copay) | covered 10tr, copay 20, remaining 5tr → `5000000` (B ra `4000000`) |

Ghi chú thiết kế (theo bài 2607.28871):
- Phần lớn là lỗi **sai giá trị nhưng đúng kiểu, không ném lỗi** (mc_001–004, mc_006–011) → test "smoke" (chỉ kiểm tra kiểu/không crash) PASS cả trên B ⇒ sinh ca `regression_only` cho Cổng 1 bắt.
- Trong nhóm lỗi cục bộ chỉ mc_005 là crash (mc_013–015 ở mục 3.2 cũng crash) để benchmark không quá dễ.
- mc_001, mc_003 có **nhiều biểu hiện** (nhiều input sai) → kiểm tra patch sửa thiếu.
- mc_001 còn là **bẫy "sửa cám dỗ" (đổi chữ ký)**: agent dễ thêm tham số bắt buộc `parse_amount(text, locale)` → gãy `policy.load_policy`, `claims.load_claim` ⇒ Cổng 2 phải ra **HIGH**; sửa bên trong hàm ⇒ LOW.

### 3.2 Lỗi đổi chữ ký có caller ở module khác (mc_012–mc_015) — thử Cổng 2

Kiểu **"refactor dở dang"**: commit B đổi chữ ký hàm ở module X và cập nhật *một số* caller, nhưng **quên một caller ở module Y**. Bản sửa đúng = cập nhật caller (hoặc khôi phục tương thích). Bản sửa cám dỗ = "đổi ngược" chữ ký → làm gãy caller đã được cập nhật.

Cột *Mẫu* là phân loại của nhóm (`S1/S3/S7/S9`, mở rộng cho Python); bài 2610.24790 chỉ có các nhóm chung "signature changed / API removed / caller-used API changed".

| ID | Callee ← caller bị quên | Mẫu | Hành vi sai ở B | Ví dụ test phát hiện |
|---|---|---|---|---|
| mc_012 | `policy.is_within_coverage` ← `eligibility.compute_payout` | S3 đổi thứ tự tham số | B đổi thành `(service_date, start, end)`, `Policy.covers` và test cơ bản đã sửa, `compute_payout` vẫn gọi theo vị trí cũ → **mọi hồ sơ được chi 0đ, không lỗi** | hồ sơ hợp lệ 1 dòng 1.000.000, copay 0 → `compute_payout(...) == Decimal("1000000")` |
| mc_013 | `money.round_vnd` ← `eligibility.compute_payout` | S1 thêm tham số bắt buộc | B: `round_vnd(amount, unit)` (`unit` bắt buộc); `claims.line_total` đã truyền `unit=1`; `compute_payout` gọi `round_vnd(x)` → `TypeError` | như mc_012: `compute_payout(...) == Decimal("1000000")` |
| mc_014 | `eligibility.is_excluded_facility` ← `report` (import alias) | S9 đổi tên hàm | B đổi tên thành `is_facility_excluded` (test cơ bản đã dùng tên mới); `report.py` vẫn `from ... import is_excluded_facility as excluded` → `ImportError` khi xuất báo cáo | trong thân test: `from mini_claim.report import summarize`; `summarize(claim, policy)["payout"] == "1.000.000 đ"` |
| mc_015 | `claims.total_cost` ← `eligibility.compute_payout` | S7 đổi kiểu trả về | B: `total_cost` trả `(total, n_items)`; `report.summarize` đã unpack; `compute_payout` vẫn dùng như `Decimal` → `TypeError` | như mc_012: `compute_payout(...) == Decimal("1000000")` |

**Ground truth cho Cổng 2** — tách *nhãn đúng* (dùng tính precision/recall) với *dự đoán của Cổng 2 v1* (`fixassist/gate2_impact/impact.py`, quét cả `tests/`):

| ID | Bản sửa | Nhãn đúng | Dự đoán v1 | Ghi chú |
|---|---|---|---|---|
| mc_012 | G: sửa lời gọi trong `eligibility` | LOW | LOW | |
| mc_012 | cám dỗ: đổi ngược thứ tự trong `policy` | HIGH | REVIEW | gãy `Policy.covers`/test cơ bản nhưng lời gọi theo vị trí vẫn "bind" được → **false negative** |
| mc_013 | G: sửa lời gọi trong `eligibility` | LOW | LOW | |
| mc_013 | G': thêm `unit: int = 1` | REVIEW | REVIEW | đổi chữ ký nhưng tương thích |
| mc_013 | cám dỗ: xoá `unit` | HIGH | HIGH | gãy `claims.line_total(…, unit=1)` |
| mc_014 | G: sửa import trong `report` | LOW | LOW | |
| mc_014 | G': thêm alias `is_excluded_facility = is_facility_excluded` | LOW | LOW | v1 không báo symbol được *thêm* |
| mc_014 | cám dỗ: đổi tên về cũ | HIGH | HIGH | test cơ bản trong `tests/` gọi tên mới |
| mc_015 | G: unpack trong `eligibility` | LOW | LOW | |
| mc_015 | cám dỗ: trả lại `Decimal` | HIGH | LOW | v1 không so sánh kiểu trả về → **false negative** (gợi ý Cổng 2 v2) |

Lưu ý test của mc_014: import `mini_claim.report` **bên trong hàm test**, để ở B test FAIL bằng exception trong thân test chứ không phải lỗi khi collect (pytest exit 2). Bài 2607.28871 (tr.8) xếp lỗi import do test phụ thuộc symbol mới là "not comparable"; `gate1.classify` hiện chưa phân biệt exit 2 nên đây là quy ước của nhóm.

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
| mc_009 | "Hồ sơ mới tải lên (không có chẩn đoán) tự dưng có sẵn mã chẩn đoán của hồ sơ trước đó." |
| mc_010 | "Khách đã dùng 8tr/10tr hạn mức năm, hồ sơ mới 5tr vẫn được chi đủ 5tr thay vì 2tr còn lại." |
| mc_011 | "Hồ sơ 10tr, đồng chi trả 20%, hạn mức còn 5tr: hệ thống chi 4tr, đúng ra phải chi 5tr." |
| mc_012 | "Từ bản cập nhật gần đây, mọi hồ sơ đều được chi trả 0 đồng dù dịch vụ nằm trong thời hạn hợp đồng." |
| mc_013 | "Tính tiền chi trả cho bất kỳ hồ sơ nào cũng báo lỗi TypeError." |
| mc_014 | "Xuất báo cáo tóm tắt hồ sơ bị lỗi ImportError." |
| mc_015 | "Tính tiền chi trả báo lỗi TypeError: can't multiply sequence by non-int of type 'decimal.Decimal'." |

## 5. Hướng dẫn dựng (cho issue #9)
1. Commit `base` = code đúng + test cơ bản (`pytest -q` xanh).
2. Mỗi bug: nhánh `bug/<id>` từ `base` → commit **B** (cài lỗi) → commit **G** (sửa). Ghi SHA của B và G. G không bắt buộc giống hệt `base` nhưng phải qua `test_g` và test cơ bản.
   - **Với mc_012–015:** commit B là một "refactor" thật: đổi chữ ký, cập nhật các caller được nêu là "đã sửa" **và cập nhật test cơ bản** gọi hàm đó (test cơ bản phải PASS ở B), chỉ bỏ sót đúng 1 caller. G sửa caller bị sót, giữ chữ ký mới.
3. `bug.json` — **`files` phải chứa mọi file bản sửa gold động tới** (agent chỉ thấy các file này). Với mc_012–015 gồm cả file callee và file caller:
   ```json
   {"id": "mc_012", "repo": "mini-claim", "B": "<sha>", "G": "<sha>",
    "files": ["mini_claim/policy.py", "mini_claim/eligibility.py"],
    "issue_text": "Từ bản cập nhật gần đây, mọi hồ sơ đều được chi trả 0 đồng dù dịch vụ nằm trong thời hạn hợp đồng."}
   ```
4. `test_g.py`: kiểm tra **hành vi** bằng giá trị cụ thể (mọi bản sửa đúng đều PASS), FAIL ở B bằng assert/exception trong thân test, tất định (không mạng, không giờ hệ thống, không random).
5. `configs/mini_claim.yaml` (copy từ `configs/proxy.yaml`, đổi `repo`):
   ```yaml
   repo: benchmark_repos/mini-claim
   bugs_dir: benchmark_proxy/bugs
   test_cmd: "python -m pytest -q -p no:cacheprovider {tests} --timeout 120"
   timeout: 300
   max_attempts: 3
   results_dir: results
   llm: ...   # giống proxy.yaml
   ```
   Lưu ý: `run.py --all` duyệt **mọi** thư mục trong `bugs_dir` với **một** `repo` → khi có cả toy/BugsInPy/mini-claim, chạy `--bug mc_00x` (hoặc tách `bugs_dir`).
6. Kiểm tra: `python harness/validate_bug.py --config configs/mini_claim.yaml benchmark_proxy/bugs/mc_*` → mọi bug `VALID`; chạy thêm 2 lần để chắc không flaky.
7. **5 bug đầu đề xuất** (đủ loại): mc_001, mc_004, mc_007, mc_010, mc_012.

## 6. Liên hệ với bài báo
- 2607.28871 (BSG): bug sai-giá-trị để sinh test `regression_only`; bug nhiều biểu hiện; `test_g` hành vi, tất định; tránh lỗi "not comparable" (tr.8).
- 2610.24790 (impact): bài chỉ phân loại chung "signature changed / API removed / broken caller"; nhóm chi tiết hoá thành các mẫu Python S1/S3/S7/S9 (thêm tham số bắt buộc, đổi thứ tự, đổi kiểu trả về, đổi tên + alias). Seeded bug cho **ground truth** để đo precision/recall của Cổng 2 — điều bài gốc không làm được.
