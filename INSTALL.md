# Hướng dẫn cài đặt — Installation Guide

FixAssist là công cụ dòng lệnh bằng Python, không có thành phần biên dịch gốc. Có thể cài trực tiếp
bằng môi trường ảo hoặc chạy trong Docker. Tài liệu này mô tả đủ để một người ngoài nhóm cài, chạy thử
và kiểm tra việc cài thành công.

> **Mã nguồn nằm trong `Code/`** (cấu trúc nộp môn). Sau khi clone, `cd fixassist/Code` rồi chạy các lệnh
> dưới đây từ đó. Dữ liệu kết quả ở `../Experiments/raw_results/`, hồ sơ triển khai ở `../Industrial_Evaluation/`.

## 1. Yêu cầu hệ thống

| Thành phần | Yêu cầu |
|---|---|
| Hệ điều hành | Linux hoặc macOS (đã kiểm trên Ubuntu 22.04 và macOS 14); Windows chạy được qua WSL2 |
| CPU | Bất kỳ x86-64 hoặc ARM64; không cần GPU |
| RAM | ≥ 4 GB (chạy benchmark nhiều tiến trình nên có ≥ 8 GB) |
| GPU | **Không cần.** Mô hình ngôn ngữ được gọi qua API, không chạy cục bộ |
| Ổ đĩa | ≥ 2 GB cho mã nguồn, môi trường ảo và các repo benchmark |
| Mạng | Cần truy cập endpoint LLM (OpenAI-compatible hoặc Anthropic-compatible) khi chạy live mode |

## 2. Phiên bản ngôn ngữ, thư viện, framework

- **Python** ≥ 3.10 (khai báo trong `pyproject.toml`; đã kiểm trên 3.10–3.13).
- **git** ≥ 2.30 (harness dùng `git worktree`, `git apply --recount`).
- Thư viện bắt buộc: `pyyaml`, `openai`, `anthropic`.
- Nhóm tùy chọn cài theo nhu cầu:
  - `dev` — `pytest`, `pytest-timeout` (chạy bộ kiểm thử).
  - `agentic` — `langchain`, `langgraph`, `langchain-openai`, `langchain-anthropic` (engine agentic và Cổng 2 lai rule+LLM).
  - `ci` — `markdown`, `jinja2` (soạn thư thông báo cho chế độ shadow/intake).

## 3. Tải mã nguồn từ GitHub

```bash
git clone https://github.com/fixassist-team/fixassist.git
cd fixassist
```

Kho mini-claim (15 lỗi dùng trong RQ1/RQ3) là kho công khai riêng; tải khi cần:

```bash
git clone https://github.com/fixassist-team/mini-claim benchmark_repos/mini-claim
```

## 4. Khởi tạo môi trường và cài đặt

```bash
python3.10 -m venv .venv
source .venv/bin/activate            # Windows (WSL khuyến nghị): source .venv/bin/activate
pip install -e ".[dev,agentic,ci]"   # cài gói ở chế độ editable kèm mọi phần tùy chọn
```

> Nếu chỉ chạy engine `procedural` và không dùng Cổng 2 lai, có thể bỏ `agentic`:
> `pip install -e ".[dev]"`.

## 5. Cấu hình mô hình AI, API và biến môi trường

Khóa API **không bao giờ** được ghi vào mã nguồn hay commit; công cụ đọc khóa từ biến môi trường mà
tên biến do trường `llm.api_key_env` trong tệp config chỉ định.

```bash
cp .env.example .env                 # điền khóa; .env đã nằm trong .gitignore
# nội dung .env, ví dụ:
#   FIXASSIST_LLM_KEY=<khóa của bạn>
set -a && source .env && set +a      # nạp biến vào shell
```

Tệp config (`configs/<tên>.yaml`) khai báo endpoint và mô hình; sao chép từ mẫu:

```yaml
# configs/example.yaml
repo: ../benchmark_repos/mini-claim
bugs_dir: benchmark_proxy/bugs
test_cmd: "python -m pytest -q -p no:cacheprovider {tests} --timeout 120"
max_attempts: 3
results_dir: results
llm:
  base_url: https://api.openai.com/v1   # endpoint OpenAI-compatible bất kỳ
  model: gpt-4o-mini
  api_key_env: FIXASSIST_LLM_KEY        # TÊN biến môi trường chứa khóa
  temperature: 0.2
```

- Endpoint **OpenAI-compatible**: đặt `llm.base_url`, `llm.model`, `llm.api_key_env`.
- Endpoint **Anthropic-compatible** (ví dụ GLM-5.3 nội bộ qua GreenNode): thêm `llm.provider: anthropic`.
- Chi tiết các nhà cung cấp đã thử: `docs/llm_providers.md`.
- Config trỏ endpoint nội bộ (`configs/*_glm.yaml`) **không được commit** (đã loại trong `.gitignore`).

## 6. Kiểm tra việc cài đặt thành công

```bash
# (a) bộ kiểm thử: không cần khóa LLM (fixer/validator được giả lập)
PYTHONPATH=. python -m pytest -q          # kỳ vọng: toàn bộ test PASS (144 test)

# (b) tạo repo đồ chơi + 3 bug mẫu, chạy được ngay không cần đợi ai
python benchmark_proxy/toy/make_toy.py
python harness/validate_bug.py --config configs/proxy.yaml benchmark_proxy/bugs/toy_*

# (c) một lượt sửa lỗi hoàn chỉnh (cần khóa LLM đã cấu hình ở mục 5)
python run.py --config configs/proxy.yaml --bug toy_001 --engine agentic --mode gate+feedback
```

Cài đặt coi là thành công khi: (a) toàn bộ test PASS; (b) ba bug đồ chơi được xác thực hợp lệ; và
(c) lệnh ở (c) sinh ra tệp `results/toy_001/agentic_gate+feedback_s0.json`.

## 7. Chạy bằng Docker (tùy chọn, khuyến nghị cho triển khai)

```bash
docker build -f docker/Dockerfile -t fixassist-orchestrator:latest .
docker run --rm --network host --env-file .env \
  --entrypoint python fixassist-orchestrator:latest -m pytest -q
```

Tệp dựng image: `docker/Dockerfile`, `docker/entrypoint.sh`. `.dockerignore` loại `.env`, `results_*`,
`sandbox/` khỏi build context để không lọt bí mật.

## 8. Các lỗi thường gặp và cách xử lý

| Hiện tượng | Nguyên nhân | Cách xử lý |
|---|---|---|
| `conftest.py` không nạp được / `ModuleNotFoundError: fixassist` | chưa `pip install -e` hoặc thiếu `PYTHONPATH` | chạy `pip install -e ".[dev,agentic]"`, hoặc đặt `PYTHONPATH=.` khi gọi pytest |
| `RuntimeError: Thiếu API key: export FIXASSIST_LLM_KEY=...` | chưa nạp khóa LLM | `set -a && source .env && set +a`; kiểm tra tên biến khớp `llm.api_key_env` |
| Engine agentic báo thiếu `langchain`/`langgraph` | chưa cài phần `agentic` | `pip install -e ".[agentic]"` |
| Cổng 2 lai in cảnh báo "dùng rule" | thiếu langchain/config/key cho LLM judge | không chặn CI; cài `agentic` + cấu hình `llm` nếu muốn tầng LLM |
| `git apply` báo lỗi khi áp diff | diff thô sai số dòng | đã xử lý trong `precheck` (`--recount`/dựng lại hunk); nếu vẫn lỗi, kiểm tra repo đích sạch |
| replay/shadow từ chối chạy | repo không phải bản clone sandbox | chạy `python -m fixassist.ci.sandbox <repo gốc> <đích>` trước |

Xem thêm `USAGE.md` (hướng dẫn sử dụng, 3 kịch bản chạy thử) và `REPRODUCE.md` (tái lập số liệu báo cáo).
