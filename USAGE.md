# Hướng dẫn sử dụng và chạy thử — User Guide / Quick Start

Tài liệu này giúp người dùng thực hiện một quy trình hoàn chỉnh từ dữ liệu đầu vào đến kết quả đầu ra.
Mọi lệnh chạy được ngay sau khi cài theo `INSTALL.md`; ba kịch bản ở Mục 5 không cần chờ hạ tầng của nhóm.

> **Chạy mọi lệnh dưới đây từ `Code/`** (`cd Code`). Đặc tả bug ở `Code/benchmark_proxy/bugs/`,
> kết quả thô ở `../Experiments/raw_results/`.

## 1. Định dạng dữ liệu đầu vào

Một **bug** là một thư mục trong `benchmark_proxy/bugs/<id>/` gồm:

- `bug.json` — đặc tả bug:
  ```json
  {
    "id": "toy_001",
    "repo": "toy-claim",
    "B": "<commit lỗi (buggy)>",
    "G": "<commit vàng (gold), chỉ để dựng test ẩn>",
    "files": ["m/calc.py"],
    "issue_text": "Mô tả triệu chứng lỗi, input tái hiện, kết quả mong đợi/thực tế"
  }
  ```
- `test_g.py` — **test ẩn** (hidden test) dùng để chấm kết quả; công cụ không đưa test này cho LLM.

Đầu vào tối thiểu mà người dùng cung cấp cho công cụ là: một repo git ở trạng thái lỗi (commit `B`),
mô tả lỗi (`issue_text`) và danh sách tệp gợi ý. Với chế độ xử lý Merge Request/Issue thật, đầu vào là
URL GitLab + số MR/Issue (xem Mục 6–7 của `README.md`).

## 2. Dữ liệu mẫu có thể dùng ngay

```bash
python benchmark_proxy/toy/make_toy.py      # tạo repo đồ chơi toy-claim + 4 bug: toy_001..004
```

Các bug đồ chơi mô phỏng lỗi thật (ví dụ `parse_money('1.234.567')` đọc sai dấu phân tách hàng nghìn),
có đủ `bug.json` và `test_g.py`, chạy hoàn toàn cục bộ. `toy_001`–`toy_003` có mô tả đủ thông tin;
`toy_004` cố ý có mô tả thiếu thông tin để minh hoạ nhánh "không kết luận" (Kịch bản C).

## 3. Lệnh chạy cụ thể

```bash
# nạp khóa LLM (xem INSTALL.md mục 5)
set -a && source .env && set +a

# một bug, engine agentic, chế độ gate+feedback
python run.py --config configs/proxy.yaml --bug toy_001 --engine agentic --mode gate+feedback

# so sánh engine procedural trên cùng bug
python run.py --config configs/proxy.yaml --bug toy_001 --engine procedural --mode gate+feedback

# chạy toàn bộ bug trong bugs_dir, nhiều engine/chế độ/seed
python run.py --config configs/proxy.yaml --all --engines agentic,procedural \
    --modes no-gate,gate,gate+feedback,gate+resample --seeds 2

# tổng hợp chỉ số
python eval/metrics.py results/
```

Bốn **chế độ** (áp dụng cho cả hai engine):

| Chế độ | Ý nghĩa |
|---|---|
| `no-gate` | 1 lượt, không qua cổng (đối chứng: agent thuần) |
| `gate` | 1 lượt + Cổng 1 (chỉ đề xuất khi có bằng chứng kiểm thử) |
| `gate+feedback` | tối đa 3 lượt, bơm phản hồi từ Cổng 1 vào lượt sau |
| `gate+resample` | tối đa 3 lượt, **không** bơm phản hồi (đối chứng tách tác động của nội dung phản hồi) |

## 4. Kết quả đầu ra và cách đọc

Mỗi lượt sinh một tệp `results/<bug>/<engine>_<mode>_s<seed>.json` gồm các trường:

| Trường | Ý nghĩa |
|---|---|
| `patch.diff` | bản vá đề xuất (diff đã chuẩn hoá, áp được) |
| `gate1` | kết quả Cổng 1 (có bằng chứng repro FAIL@B/PASS@S hay không) |
| `gate2` | nhãn tác động nơi gọi: `LOW` / `REVIEW` / `HIGH` |
| `proposed` | công cụ có **đề xuất** bản vá cho người rà soát không |
| `fixed` | bản vá có qua **test ẩn** `test_g` không (chỉ để chấm, người dùng thật không có test này) |
| `tokens`, `tool_calls`, `seconds` | chi phí một lượt |

Phân biệt quan trọng: **`proposed`** là quyết định công cụ đưa ra *dựa trên bằng chứng* (người dùng thấy
được); **`fixed`** là nhãn chấm *ẩn* để đánh giá, không có trong triển khai thật. Độ chính xác của đề xuất
= P(`fixed` | `proposed`).

## 5. Ba kịch bản chạy thử hoàn chỉnh

### Kịch bản A — trường hợp thông thường (bản vá đúng, có bằng chứng)
```bash
python run.py --config configs/proxy.yaml --bug toy_001 --engine agentic --mode gate+feedback -v
```
Kỳ vọng: Cổng 1 dựng được test repro FAIL@B/PASS@S → `proposed=true`, `fixed=true`, `gate2=LOW`.
Công cụ đã hoạt động đúng khi tệp JSON có `proposed=true` **và** `fixed=true`.

### Kịch bản B — trường hợp biên (bản vá đổi chữ ký, Cổng 2 cảnh báo)
```bash
# Cổng 2 trên tập ground truth mini-claim (gồm các ca đổi chữ ký); chạy được, không cần khóa LLM
git clone https://github.com/fixassist-team/mini-claim benchmark_repos/mini-claim   # nếu chưa có
python eval/gate2_eval.py --repo benchmark_repos/mini-claim --out results/gate2_eval.md
```
Tập này có những bản vá **đổi chữ ký hàm** mà nơi gọi còn phụ thuộc — ví dụ thêm một tham số **bắt buộc**
vào `round_vnd(...)`, hoặc đổi thứ tự tham số của `is_within_coverage(...)`. Với các ca đó Cổng 2 trả nhãn
`HIGH` kèm danh sách "Caller cần rà/sửa" (`file:line`); ca chỉ thêm tham số **có default** trả `REVIEW`;
ca sửa thân hàm trả `LOW`. Mở `results/gate2_eval.md` để đối chiếu nhãn dự đoán với nhãn đúng từng ca.
Cổng 2 **không chặn merge**, chỉ cảnh báo để người rà soát quyết định.

### Kịch bản C — trường hợp công cụ KHÔNG đưa ra kết luận (thiếu bằng chứng)
```bash
# toy_004: mô tả chỉ nêu triệu chứng, không có input, giá trị mong đợi hay tên hàm:
#   "Khách hàng phản ánh số tiền phải tự trả trên vài hoá đơn gần đây có vẻ không đúng. Chưa rõ hoá đơn nào."
python run.py --config configs/proxy.yaml --bug toy_004 --engine agentic --mode gate -v
```
Lỗi của `toy_004` nằm ở một **quy tắc nghiệp vụ** mà mã nguồn không thể hiện: tỉ lệ đồng chi trả
`COPAY_RATE = 0.2` lẽ ra phải là `0.3` theo quy định mới. Đọc mã thì không thấy chỗ nào sai, và mô tả không
cho biết hoá đơn nào, số tiền đúng là bao nhiêu. Validator (chỉ được chạy trên mã lỗi B) vì vậy không có căn
cứ để viết một kiểm thử FAIL@B; fixer làm việc độc lập nên một kiểm thử đoán mò của validator chỉ PASS@S nếu
fixer tình cờ đoán trùng. Kỳ vọng: `gate1` không có bằng chứng FAIL@B/PASS@S → **`proposed=false`**, không tạo
MR — đúng thiết kế "thà không đề xuất còn hơn đề xuất sai". Với chế độ xử lý Issue/MR thật, công cụ gửi thư
nêu rõ cần bổ sung thông tin gì (input tái hiện, kết quả mong đợi/thực tế).

Đối chiếu: cùng lệnh với `--bug toy_001` (mô tả có input `'1.234.567'` và kết quả mong đợi `1234567`) thì
công cụ dựng được bằng chứng và đề xuất. Nếu đã tạo repo đồ chơi từ bản cũ (chỉ có 3 bug), xoá
`benchmark_repos/toy-claim` rồi chạy lại `python benchmark_proxy/toy/make_toy.py`.

### Trình diễn không cần khóa LLM (phát lại một lượt đã lưu)
```bash
# in lại luồng quyết định của một lượt đã chạy (Cổng 1/Cổng 2, proposed, fixed, diff) — không gọi LLM
python run.py --replay ../Experiments/raw_results/results_v3/bip_youtube-dl_1/agentic_gate_s0.json
```
Dùng khi máy chấm chưa cấu hình khóa LLM: công cụ đọc tệp JSON kết quả đã lưu và in lại toàn bộ luồng.
Nếu chạy thật mà **thiếu khóa**, công cụ báo một dòng lỗi gọn kèm gợi ý (không đổ traceback).

## 6. Tiêu chí xác định công cụ đã hoạt động đúng

- Bộ kiểm thử (`PYTHONPATH=. pytest -q`) PASS toàn bộ.
- Với bug có bản vá đúng và bằng chứng đầy đủ: `proposed=true` và `fixed=true` (Kịch bản A).
- Với bản vá rủi ro nơi gọi: Cổng 2 trả `HIGH` và chỉ đúng `file:line` caller (Kịch bản B).
- Với đầu vào thiếu bằng chứng: `proposed=false`, không tạo MR (Kịch bản C).
- Công cụ **không bao giờ tự merge**; nhãn `HIGH` không chặn pipeline.

Xem thêm `REPRODUCE.md` để tái lập các bảng số liệu trong báo cáo, và `README.md` cho các quy trình
nâng cao (so sánh engine, verify/replay/shadow trên repo thật, intake từ GitLab Issue).
