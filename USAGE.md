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
python benchmark_proxy/toy/make_toy.py      # tạo repo đồ chơi toy-claim + 3 bug: toy_001..003
```

Ba bug đồ chơi mô phỏng lỗi thật (ví dụ `parse_money('1.234.567')` đọc sai dấu phân tách hàng nghìn),
có đủ `bug.json` và `test_g.py`, chạy hoàn toàn cục bộ.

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
python -m fixassist.ci.gate_mr --repo benchmark_repos/toy-claim --base <B> --head <G>
```
Khi bản vá đổi chữ ký hàm mà nơi gọi còn phụ thuộc, báo cáo Cổng 2 trả nhãn `HIGH` kèm mục
"Caller cần rà/sửa" (`file:line`). Đây là trường hợp biên công cụ *vẫn* xử lý: không chặn merge, chỉ
bình luận cảnh báo để người rà soát quyết định.

### Kịch bản C — trường hợp công cụ KHÔNG đưa ra kết luận (thiếu bằng chứng)
```bash
# issue mô tả mơ hồ, không tái hiện được lỗi → Cổng 1 không có bằng chứng
python run.py --config configs/proxy.yaml --bug toy_003 --engine agentic --mode gate -v
```
Khi không dựng được test phân biệt lỗi (repro không FAIL@B, hoặc bản vá không PASS@S), công cụ
**không đề xuất** (`proposed=false`) và không tạo MR — đúng thiết kế "thà không đề xuất còn hơn đề xuất sai".
Với chế độ xử lý Issue/MR thật, công cụ gửi thư nêu rõ cần bổ sung thông tin gì.

## 6. Tiêu chí xác định công cụ đã hoạt động đúng

- Bộ kiểm thử (`PYTHONPATH=. pytest -q`) PASS toàn bộ.
- Với bug có bản vá đúng và bằng chứng đầy đủ: `proposed=true` và `fixed=true` (Kịch bản A).
- Với bản vá rủi ro nơi gọi: Cổng 2 trả `HIGH` và chỉ đúng `file:line` caller (Kịch bản B).
- Với đầu vào thiếu bằng chứng: `proposed=false`, không tạo MR (Kịch bản C).
- Công cụ **không bao giờ tự merge**; nhãn `HIGH` không chặn pipeline.

Xem thêm `REPRODUCE.md` để tái lập các bảng số liệu trong báo cáo, và `README.md` cho các quy trình
nâng cao (so sánh engine, verify/replay/shadow trên repo thật, intake từ GitLab Issue).
