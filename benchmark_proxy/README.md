# Benchmark proxy (owner #6)
Mỗi bug: `bugs/<id>/bug.json` + `bugs/<id>/test_g.py`. Bắt buộc VALID qua `harness/validate_bug.py`.
Nguồn: (1) BugsInPy 10–15 bug nhỏ; (2) repo `mini-claim` tự viết, cài ~15 bug cùng loại repo thật:
crash khi thiếu field · int vs Decimal · parse tiền "1.234.567,5" · list/chuỗi rỗng · sai page index · IoU +1 · dedupe.

## (2) mini-claim: 5/15 bug VALID (mc_001, 004, 007, 010, 012)
Repo [`fixassist-team/mini-claim`](https://github.com/fixassist-team/mini-claim), dựng theo `docs/mini_claim_spec.md`.
`main` = tag `base` (code đúng + 19 test cơ bản); mỗi bug một nhánh `bug/<id>` tách từ `base` gồm 2 commit B → G.
Test cơ bản PASS ở mọi B và G; `test_g.py` chỉ nằm ở đây, không có trong mini-claim.
```bash
git clone https://github.com/fixassist-team/mini-claim benchmark_repos/mini-claim
python harness/validate_bug.py --config configs/mini_claim.yaml benchmark_proxy/bugs/mc_*      # Windows: PYTHONUTF8=1
python run.py --config configs/mini_claim.yaml --bug mc_001        # không dùng --all: bugs_dir có cả toy/BugsInPy
```
| Bug | Module | Loại | Ở B (giá trị test_g thấy) | Cổng 2 trên G |
|---|---|---|---|---|
| mc_001 | money | parse tiền, nhiều biểu hiện | `"1.234.567,50"` → `123456750` | LOW |
| mc_004 | policy | off-by-one ngày | ngày cuối hợp đồng bị từ chối | LOW |
| mc_007 | claims | bỏ quên số lượng | 2 × 150.000 → `150000` | LOW |
| mc_010 | eligibility | quên tham số `used` | chi `5000000` thay vì `2000000` | LOW |
| mc_012 | policy ← eligibility | S3 đổi thứ tự tham số, quên 1 caller | mọi hồ sơ chi `0`, không lỗi | LOW (sửa caller) |

Kiểm: 3 lần chạy liên tiếp đều VALID; B fail bằng `AssertionError` trong thân test (không phải lỗi import/collect).
Ví dụ bug.json:
```json
{"id": "mc_001", "repo": "mini-claim", "B": "<sha>", "G": "<sha>",
 "files": ["mini_claim/money.py"],
 "issue_text": "Số tiền '1.234.567' bị đọc thành 1.234 thay vì 1234567"}
```

## (1) BugsInPy – youtube-dl: 12 bug VALID

Bug thật lấy từ [BugsInPy](https://github.com/soarsmu/BugsInPy), chuyển bằng `tools/import_bugsinpy.py`.
Mọi bug đều FAIL@B **vì đúng hành vi lỗi** (AssertionError/exception trong code được sửa), không phải vì import
hay môi trường; script `--check` tự loại các trường hợp fail "sai lý do" (ImportError, lỗi collect, timeout).

### Tạo lại (một lần trên mỗi máy)
```bash
git clone https://github.com/soarsmu/BugsInPy  benchmark_repos/BugsInPy
git clone https://github.com/ytdl-org/youtube-dl benchmark_repos/youtube-dl          # cần full history
# venv riêng cho repo đích: bug.info ghi Python 3.7; code cũ không chạy ổn trên 3.12+.
uv venv benchmark_repos/.venvs/youtube-dl --python 3.8        # hoặc: python3.8 -m venv ...
uv pip install --python benchmark_repos/.venvs/youtube-dl "pytest<8" pytest-timeout
export PYTHONUTF8=1                                            # Windows: file test có ký tự Unicode
python tools/import_bugsinpy.py --project youtube-dl --check --ids 1 2 4 5 11 12 13 15 17 18 20 28
python harness/validate_bug.py --config configs/bugsinpy_youtube-dl.yaml benchmark_proxy/bugs/bip_youtube-dl_*
```
`configs/bugsinpy_youtube-dl.yaml` đặt `python: benchmark_repos/.venvs/youtube-dl` → test của repo đích chạy bằng
venv đó (không phải venv của FixAssist). `bug.json` và `test_g.py` đã commit sẵn; chỉ cần clone + venv để chạy.

### Cách sinh `test_g.py`
Lấy file test của BugsInPy **tại commit G**, dùng AST giữ lại đúng test method trong `run_test.sh` cùng helper
(hàm/class/biến cấp module, method không phải test của class) và import mà nó dùng. Nhờ vậy test không fail ở B
chỉ vì import một hàm khác mà B chưa có. `issue_text` viết tay trong `ISSUES` của script: mô tả triệu chứng
kèm ví dụ đầu vào, không nêu vị trí hay cách sửa.

### Bộ chính (12 bug)
| Bug | File sửa | Triệu chứng | Kiểu lỗi ở B |
|---|---|---|---|
| bip_youtube-dl_1 | utils.py | `match_str` xử lý sai trường boolean | sai kết quả |
| bip_youtube-dl_2 | extractor/common.py | MPD trùng `@id` → mất format | sai kết quả |
| bip_youtube-dl_4 | jsinterp.py | gọi hàm JS không đối số | exception |
| bip_youtube-dl_5 | utils.py | `unified_timestamp` với AM/PM | crash (AttributeError) |
| bip_youtube-dl_11 | utils.py | `str_to_int(523)` | crash (TypeError) |
| bip_youtube-dl_12 | YoutubeDL.py | bộ lọc format phủ định `!=` | sai kết quả |
| bip_youtube-dl_13 | utils.py | `urljoin` với scheme `rtmp://` | sai kết quả |
| bip_youtube-dl_15 | utils.py | `js_to_json` với số mũ `e-16` | sai kết quả |
| bip_youtube-dl_17 | utils.py | `cli_bool_option` khi thiếu tham số | crash (AssertionError) |
| bip_youtube-dl_18 | YoutubeDL.py | url_transparent ghi đè `id/extractor` | sai kết quả |
| bip_youtube-dl_20 | utils.py | thuộc tính HTML không giá trị | sai kết quả |
| bip_youtube-dl_28 | utils.py | `unescapeHTML('&#2013266066;')` | crash (ValueError) |

### Dự phòng: đạt `--check` nhưng không đưa vào bộ chính
youtube-dl #3, #6, #7, #16, #19, #23, #27, #29, #34, #37, #41, #43 đều VALID (FAIL@B đúng lý do, PASS@G) nhưng
trùng hàm với bộ chính (`unescapeHTML`, `js_to_json`, `unified_strdate`, `parse_dfxp_time_expr`), hoặc là thay đổi
hợp đồng thay vì sửa lỗi (#6 đổi giá trị trả về 0.0 → None, #16 đổi đầu vào str → bytes), hoặc phụ thuộc biến môi
trường hệ điều hành (#19). Muốn mở rộng benchmark: thêm id vào lệnh `--ids` ở trên.

### Không chọn (chưa thử)
| Bug / project | Lý do |
|---|---|
| youtube-dl #10, #25, #26, #21 | cùng test method với bug khác (`test_js_to_json_realworld` như #7/#15, `test_urljoin` như #13) |
| youtube-dl #22, #24, #8, #9, #30 | cùng vùng code với bug đã chọn (`match_filter` ~ #1; chọn/lọc format trong `YoutubeDL.py` ~ #12) |
| youtube-dl #31–33, #35, #38–40, #42 | patch sửa kèm extractor (`minhateca`, `npo`, `drtv`, `arte`, `facebook`, `f4m`…) chỉ để theo API mới của `utils.py`; triệu chứng nằm ở `utils.py` nhưng `files` dài, nhiễu cho agent |
| youtube-dl #14, #36 | test extractor cụ thể (YouTube chapters, URL Facebook); ưu tiên test đơn vị thuần |
| tqdm, thefuck, httpie | chưa cần (youtube-dl đã đủ); httpie phụ thuộc `requests` phiên bản cũ. Script đọc được cả `run_test.sh` dạng pytest (`path::name`) nhưng **chưa chạy thử** trên project khác; cần venv + `configs/bugsinpy_<project>.yaml` tương ứng |
