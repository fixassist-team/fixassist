# Code — chỉ mục

Để **không phá vỡ import, cấu hình, CI và khả năng chạy lại thực nghiệm** (theo lưu ý của giảng viên:
*"Không di chuyển hoặc đổi tên tệp làm mất liên kết"*), mã nguồn FixAssist được giữ nguyên **ở gốc kho**.
Thư mục này là **chỉ mục** trỏ tới các thành phần theo cấu trúc `Code/` mà thầy đề xuất:

| Mục trong cấu trúc đề xuất | Vị trí thật trong kho |
|---|---|
| `Code/src/` | `fixassist/` (gói Python: `agentic/`, `agent/`, `gate1_bsg/`, `gate2_impact/`, `validate/`, `ci/`, `schema.py`, `config.py`), `run.py`, `harness/` |
| `Code/tests/` | `tests/` (144 test; chạy `PYTHONPATH=. python -m pytest -q`) |
| `Code/configs/` | `configs/` (mẫu `example.yaml`; config trỏ endpoint nội bộ không commit) |
| `Code/examples/` | `benchmark_proxy/` (bug mẫu + `toy/make_toy.py`), `demo_gate1.py` |
| `Code/scripts/` | `tools/`, `eval/`, `run_compare.sh`, `run.sh` |
| Prompt | `prompts/` |
| Dockerfile / entrypoint | `docker/` |

Hướng dẫn cài đặt: [`../INSTALL.md`](../INSTALL.md) · sử dụng và chạy thử: [`../USAGE.md`](../USAGE.md).
Kiến trúc và quan hệ mô-đun: phần đầu [`../README.md`](../README.md) và `docs/architecture.md`.
