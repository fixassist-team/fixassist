# FixAssist – LLM Fix Assistant có cổng kiểm chứng

Đồ án môn học (Đề tài 4 – Chương 12), ứng dụng vào quy trình xử lý bug & code review tại GreenNode.

```
Bug ticket ─► Engine sinh patch ─► precheck ─► Cổng 1: BSG evidence ─► Cổng 2: repo impact ─► Comment MR ─► Reviewer quyết định
              (agentic | procedural)            │ test FAIL trên B, PASS trên S?
                     ▲                          │
                     └──────── feedback ────────┘  (tối đa 3 vòng)
```
- **Nguyên tắc**: LLM chỉ sinh diff và sinh test/check; harness chạy, chấm và quyết định. LLM không tự báo PASS/FAIL.
- **Cổng 1** (arXiv 2607.28871): test tái hiện phải FAIL trên code lỗi (B) và PASS sau patch (S = B + patch).
- **Cổng 2** (arXiv 2610.24790): thay đổi signature/contract + caller bị ảnh hưởng → LOW / REVIEW / HIGH.
- **Thiết kế** (arXiv 2506.23749): không fine-tune; nhóm thống nhất dùng engine **agentic**, giữ **procedural** làm baseline.

## Câu hỏi nghiên cứu (RQ)
- **RQ1 (độ tin cậy Cổng 1):** cổng dựa trên bằng chứng kiểm thử (FAIL@B/PASS@S) có cải thiện *độ chính xác của đề xuất* so với agent không cổng không, và từ chối nhầm bao nhiêu bản vá đúng?
- **RQ2 (vòng phản hồi & chi phí):** phản hồi có nâng tỉ lệ sửa đúng so với thử lại không kèm phản hồi (`gate+resample`) không, đổi lại token/thời gian ra sao, và agentic có hơn procedural đủ bù chi phí?
- **RQ3 (Cổng 2):** phân tích ảnh hưởng (luật và luật + LLM) phát hiện bản vá làm vỡ nơi gọi chính xác đến đâu?
- **RQ4 (triển khai tại GreenNode):** replay / shadow / pilot cho thấy hiệu quả gì trên commit/MR thật?

Trả lời RQ ở báo cáo (`Report/`, `Paper/`); số liệu sinh từ `eval/make_tables.py` và `eval/gate2_eval.py`.

## Hai engine sinh patch, một harness
`run.py --engine {agentic|procedural}` (mặc định `agentic`): cả hai chạy qua cùng precheck, Cổng 1 (`gate1_bsg.gate1`), Cổng 2 và chấm ẩn `test_g`.

**agentic** (`fixassist/agentic/`, LangGraph + LangChain) – mặc định của nhóm
```
fixer ─► precheck ─► validator ─► run_checks ─► gate1 ─► decide ─► END
  ▲      [cố định]   (sinh check)  [chạy B/S]   [chung]      │
  └──── feedback: diff không áp được / repro vẫn FAIL / check preserve bị phá ◄┘
```
- **fixer agent**: chỉ nhận issue + tên file gợi ý, tự đọc repo bằng tool chỉ-đọc (`read_file`, `grep`, `list_files`, `find_callers`), trả về diff. Prompt `prompts/fixer_v2.txt`.
- **validator agent**: độc lập với fixer, viết check pytest `repro` / `preserve` / `caller`; chỉ được chạy thử trên B (`run_on_base`), nộp qua `propose_check`. Prompt `prompts/validator_v1.txt`.
- **Bộ validate cố định** (`fixassist/validate/`): precheck (áp được, compile được), hợp đồng tại B (repro FAIL, preserve/caller PASS), chạy check trên S, Cổng 1.
- Graph bên ngoài là routing tất định; phần "agent" là vòng ReAct bên trong fixer và validator.

**procedural** (`fixassist/agent/repair.py`) – baseline
- Mỗi vòng 1 lần gọi LLM, prompt chứa sẵn mã nguồn các file gợi ý (`prompts/repair_v1.txt`), trả về 1 diff + 1 test repro.

**Mode** (áp dụng cho cả hai engine): `no-gate` (1 vòng, không cổng) · `gate` (1 vòng + Cổng 1) · `gate+feedback` (tối đa 3 vòng) · `gate+resample` (thử lại 3 vòng không kèm phản hồi — đối chứng).

## Tái lập số liệu trong báo cáo

> Mã nguồn nằm trong `Code/` — **chạy mọi lệnh từ đó** (`cd Code`). Dữ liệu kết quả ở `../Experiments/raw_results/`.

| Dữ liệu | Thư mục | Lệnh sinh bảng (chạy trong `Code/`) |
|---|---|---|
| Lần chạy 08–09/12 (mini-claim, QuixBugs, BugsInPy; 960 lượt) | `../Experiments/raw_results/results_v2/` | `python eval/make_tables.py ../Experiments/raw_results/results_v2 --engine agentic` |
| Cùng các lượt agentic, chấm lại sau khi sửa lỗi sàn diff thô | `../Experiments/raw_results/results_v2_rescored/` | `python eval/rescore_floor.py ...` rồi `make_tables.py` |
| Chạy lại 16/12 với mã đã sửa | `../Experiments/raw_results/results_v3/` | `python scripts/rerun_matrix.py ...` rồi `make_tables.py` |
| Mô hình thứ hai Qwen3.5-4B (17/12; agentic 592 + procedural 296 lượt) | `../Experiments/raw_results/results_qwen35/` | `python eval/make_tables.py ../Experiments/raw_results/results_qwen35 --engine agentic` |
| GreenNode (replay, shadow, 14 lỗi) — chỉ bảng ẩn danh | `../Industrial_Evaluation/Evaluation/` | `python scripts/anon_greennode.py ...` |
| Pilot mô phỏng (reviewer là LLM) | `../Industrial_Evaluation/Pilot/llm_reviewer_sim/` | xem README trong thư mục |
| Số liệu hiện trạng từ git | `../Industrial_Evaluation/AS-IS/asis_gitstats.{md,csv}` | `python scripts/asis_gitstats.py <repo> --since ... --until ...` |
| Bộ QuixBugs | `benchmark_proxy/bugs/qb_*` | `python scripts/build_quixbugs.py <QuixBugs gốc>` |
| Kho mini-claim (15 lỗi, commit B/G) | https://github.com/fixassist-team/mini-claim (công khai) | `git clone https://github.com/fixassist-team/mini-claim benchmark_repos/mini-claim` |

Kiểm thử: `cd Code && PYTHONPATH=. python -m pytest -q` (144 test; cần `pip install -e ".[agentic,ci]"`).

## Bắt đầu nhanh
```bash
cd Code                                      # mã nguồn nằm trong Code/ (cấu trúc nộp môn)
python3.10 -m venv ../.venv && source ../.venv/bin/activate
pip install -e ".[dev,agentic]"
pytest -q
python benchmark_proxy/toy/make_toy.py       # tạo repo đồ chơi + 3 bug mẫu (chạy được ngay, không cần chờ ai)
cp .env.example .env                         # điền FIXASSIST_LLM_KEY; không commit .env. Xem docs/llm_providers.md
set -a && source .env && set +a              # BASE_URL / MODEL để trống → mặc định trong configs/proxy.yaml
python harness/validate_bug.py --config configs/proxy.yaml benchmark_proxy/bugs/*
python run.py --config configs/proxy.yaml --bug toy_001 --engine agentic --mode gate+feedback
python run.py --config configs/proxy.yaml --bug toy_001 --engine procedural --mode gate+feedback
python eval/metrics.py results/
```
- `-v` / `-vv`: log từng bước của agent (tool call, kết quả tool).
- Kết quả: `results/<bug>/<engine>_<mode>_s<seed>.json` (patch, gate1, gate2, fixed, proposed, tokens, tool_calls, seconds).

## So sánh engine
```bash
WORKERS=4 bash run_compare.sh                # 2 engine × 3 mode trên mini-claim (5 bug) + BugsInPy youtube-dl (12 bug)
ENGINES=agentic SEEDS=3 bash run_compare.sh  # chỉ agentic, 3 seed; job đã có kết quả thì bỏ qua
```
Bảng tổng hợp: `results_compare/{mini_claim,bugsinpy}.csv` (fix_rate, proposed_rate, bug_discriminating_rate, avg_tokens, avg_tool_calls, avg_seconds).

## Cổng 2 trên một Merge Request (comment-only, không bao giờ merge)
```bash
python -m fixassist.ci.gate_mr --repo benchmark_repos/toy-claim --base <B> --head <G>
python -m fixassist.ci.gate_mr --repo benchmark_repos/toy-claim --base <B> --diff-file some.diff
# post báo cáo thành note: không có --gitlab-url → mock, ghi ra results/mr_notes/
python -m fixassist.ci.gate_mr --repo ... --base <B> --head <G> --post --project grp/app --mr 12
# GitLab thật (token trong env GITLAB_TOKEN, không hard-code)
python -m fixassist.ci.gate_mr --repo ... --project grp/app --mr 12 --gitlab-url https://gitlab.example.com --post
```
Khi nhãn HIGH, báo cáo có mục **"Caller cần rà/sửa"**: `file:line`, lời gọi, và gợi ý cần sửa gì.

Đo precision/recall của Cổng 2 trên mini-claim (ground truth theo `docs/mini_claim_spec.md`):
```bash
git clone https://github.com/fixassist-team/mini-claim benchmark_repos/mini-claim
python eval/gate2_eval.py --repo benchmark_repos/mini-claim --out results/gate2_eval.md
```

**Cổng 2 lai (rule + LLM) là mặc định** của `gate_mr` – cần `pip install -e ".[agentic]"` và key LLM (mục `llm`
trong config). Thiếu langchain/config/key thì tự lùi về Cổng 2 rule (in cảnh báo, không chặn CI). Tắt hẳn bằng `--no-llm`.
Rule AST chạy trước; LLM được hỏi khi rule ra HIGH/REVIEW/INCONCLUSIVE (tuỳ chọn cả LOW) để bắt lỗi ngữ nghĩa rule
không thấy (đổi thứ tự tham số, đổi kiểu trả về...) và kiểm chứng nhãn HIGH.
- Nâng nhãn: confidence ≥ `--min-conf` (0.6); ra HIGH phải chỉ đúng `file:line` caller có thật.
- Hạ HIGH: confidence ≥ `--min-conf-down` (0.9) **và** chỉ rõ mọi caller rule đánh HIGH là an toàn; hạ tối đa về REVIEW.
- Các nhãn khác không bị hạ; LLM lỗi → giữ nhãn rule.
```bash
python -m fixassist.ci.gate_mr --repo ... --base <B> --head <G> --config configs/proxy.yaml   # lai, mặc định
python -m fixassist.ci.gate_mr --repo ... --base <B> --head <G> --no-llm                       # chỉ rule
python eval/gate2_eval.py --repo benchmark_repos/mini-claim --llm --config configs/proxy.yaml --consult REVIEW,INCONCLUSIVE,LOW
```

## Verify commit `fix` trên repo thật (bước 0 replay, bước 1 shadow)
Chế độ **verify**: dev đã sửa, bot kiểm chứng. Mỗi commit `fix...` là một bug: B = commit cha, issue = message,
diff của commit thay cho fixer; validator viết check, Cổng 1 chạy repro tại B/S, Cổng 2 trên cùng diff (`fixassist/ci/verify.py`).
```bash
# clone sandbox: repo gốc chỉ bị ĐỌC; replay/shadow từ chối chạy trên repo không có .git/fixassist-sandbox
python -m fixassist.ci.sandbox /path/demo-service ../fixassist_work/app_verify
# bước 0: offline trên commit fix cũ → results/<...>/SUMMARY.md, candidates.csv, <id>/verify.md
python -m fixassist.ci.replay --config configs/app_verify.yaml --rev src/dev --since 2026-08-01 --until 2026-09-28 --limit 30
# bước 1: shadow trên MR thật, chỉ đọc API, không post (cron: scripts/shadow_cron.sh)
python -m fixassist.ci.sandbox /path/demo-service ../fixassist_work/app_bot --remote https://gitlab.example.com/grp/app.git
python -m fixassist.ci.shadow --config configs/app_shadow.yaml --gitlab-url https://gitlab.example.com --project grp/app --target dev
```
- Lọc trước khi tốn token: tiêu đề chung chung / < 4 từ, không phải lỗi hành vi (deps, CVE, merge...), không sửa `.py`, diff quá lớn.
- Kết luận trung lập: `evidence` · `regressed` · `unconfirmed` (repro vẫn FAIL, có thể do test sai, cần người xem) · `no_repro` · `error`.
- Shadow chống chạy trùng bằng patch-id + hash message (rebase không chạy lại, amend message thì có); báo qua
  `results/<...>/reports/`, `digest.md` và `FIXASSIST_NOTIFY_WEBHOOK` (POST `{"text": ...}`) nếu đặt.
- pytest chạy với env đã lọc biến TOKEN/SECRET/KEY (`gate1_bsg.gate.sandbox_env`).

## Vá bug từ GitLab Issue (`fixassist/ci/intake.py`)
Issue có `fixassist` trong tiêu đề → engine agentic (không có test ẩn, chỉ dựa Cổng 1/2) → có bằng chứng: nhánh
`fixassist/issue-<iid>` (bản vá + `tests/fixassist/test_issue_<iid>.py`) + **Draft MR** `Closes #<iid>` → mail cho người
tạo issue (`prompts/mail_fix_v1.md.j2`). Không đủ bằng chứng: không tạo MR, mail nói cần bổ sung gì. Không bao giờ merge.
```bash
python -m fixassist.ci.intake --config configs/app_fix.yaml --gitlab-url https://gitlab.example.com \
    --project grp/app --target dev --issue 12 --dry-run     # chạy engine, ghi results/.../issues/issue_12/ (patch, mail)
python -m fixassist.ci.intake ... --issue 12                  # push nhánh + Draft MR + mail
python -m fixassist.ci.intake ...                            # mọi issue mở có "fixassist" trong tiêu đề
```
- Nhận issue có chữ `fixassist` trong tiêu đề (vd `[fixassist] ...`, không phân biệt hoa thường); chữ này được bỏ khỏi tiêu đề MR/mail.
- Mô tả issue nên có: triệu chứng · input tái hiện · kết quả mong đợi · kết quả thực tế · (log/đường dẫn file).
- Chạy lại: cùng nội dung → bỏ qua; sửa mô tả → chạy lại và cập nhật MR cũ. Shadow bỏ qua MR từ nhánh `fixassist/*`.
- Người nhận mail: `<username>@FIXASSIST_EMAIL_DOMAIN` của người tạo issue + `FIXASSIST_NOTIFY_TO`.

## Cấu trúc & owner
| Đường dẫn | Nội dung | Owner |
|---|---|---|
| `fixassist/schema.py`, `fixassist/config.py`, `run.py` | schema JSON, config, harness `--engine` | #1 Leader |
| `fixassist/agentic/` | engine agentic: graph, fixer, validator, tool | #1 Leader |
| `fixassist/validate/` | bộ validate cố định (precheck, hợp đồng B/S của check) | #1 Leader |
| `fixassist/agent/` | engine procedural (baseline) | #3 |
| `fixassist/gate1_bsg/`, `harness/` | Cổng 1, worktree B/S/G | #4 |
| `fixassist/gate2_impact/`, `fixassist/ci/` | Cổng 2, comment MR | #5 |
| `eval/`, `scripts/`, `benchmark_proxy/`, `run_compare.sh` | metric, benchmark, so sánh engine | #6 |
| `prompts/` | prompt fixer / validator / repair | #2 |
| `docs/` | tài liệu | #2, #7 |

Xem [CONTRIBUTING.md](Code/CONTRIBUTING.md) để biết quy trình làm việc.

## Hồ sơ quy trình và kiểm thử (issue #27)

Xem [bộ tài liệu chương 3](Code/docs/README.md): BPMN as-is/to-be (draw.io, SVG và PNG), test plan và bản nháp chương 3.

## Nộp môn IT5440 — Đề tài 04-TT, Nhóm M8

**Tên đề tài:** FixAssist — Sửa lỗi phần mềm bằng LLM với hai cổng kiểm chứng (ứng dụng dự án Agent Bảo hiểm, GreenNode – VNG).
**Mã nhóm:** M8 · **Bài toán thực tế:** hỗ trợ xử lý bug và code review có kiểm chứng tại Phòng IDP, GreenNode.

**Thành viên:** Bùi Minh Đức (20242056M, nhóm trưởng) · Trương Thanh Hùng (20252784M) · Phan Trọng Cường
(20252639M) · Nguyễn Thanh Tùng (20252769M) · Nguyễn Quang Minh (20252782M) · Phạm Gia Khánh (20252636M) ·
Nguyễn Thị Huê (20252584M). GVHD: PGS.TS Huỳnh Quyết Thắng.

**Mục tiêu, RQ, đóng góp:** xem [Câu hỏi nghiên cứu](#câu-hỏi-nghiên-cứu-rq) ở trên và báo cáo trong `Report/`.
**Kiến trúc & phương pháp:** sơ đồ đầu README; chi tiết trong `Report/` và `Paper/`.

### Tài liệu bàn giao (theo hướng dẫn giảng viên)

| Tài liệu | Nội dung |
|---|---|
| [`INSTALL.md`](INSTALL.md) | Hướng dẫn cài đặt (hệ điều hành, thư viện, cấu hình AI/API, kiểm tra cài đặt, lỗi thường gặp) |
| [`USAGE.md`](USAGE.md) | Hướng dẫn sử dụng và 3 kịch bản chạy thử (thường, biên, không kết luận được) |
| [`REPRODUCE.md`](REPRODUCE.md) | Gói tái lập: bảng đối chiếu kết luận → dữ liệu → script; mức độ kết quả |
| [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md) | Phân công và đóng góp từng thành viên (CRediT + viết báo cáo) |
| [`AI_USAGE.md`](AI_USAGE.md) | Khai báo công cụ AI (mô hình nghiên cứu vs trợ lý lập trình) |
| [`REVIEW_RESPONSE.md`](REVIEW_RESPONSE.md) | Đối chiếu xử lý từng nhận xét của giảng viên (lần 1 & 2) |
| [`Research/BLUEPRINT.md`](Research/BLUEPRINT.md) | Đề xuất nghiên cứu tiếp theo (Research Blueprint) |

### Sản phẩm và đường dẫn

| Thành phần | Đường dẫn |
|---|---|
| Mã nguồn (Code) | [`Code/`](Code/README.md) — `fixassist/`, `run.py`, `configs/`, `tests/`, `eval/`, `scripts/`, `benchmark_proxy/`, `docker/` |
| Báo cáo tiểu luận | `Report/` (PDF + `Report/src/` LaTeX) |
| Bài báo khoa học | `Paper/` (tiếng Việt), `Paper/en/` (bản tiếng Anh 11 trang + `supplement.pdf` bảng chi tiết; chưa gửi arXiv trước khi giảng viên duyệt nội dung và danh sách tác giả) |
| Slide | `Presentation/` |
| Thực nghiệm (dữ liệu & kết quả) | [`Experiments/`](Experiments/README.md) — `raw_results/`, `figures/` |
| Hồ sơ triển khai doanh nghiệp | [`Industrial_Evaluation/`](Industrial_Evaluation/README.md) — Survey/AS-IS/TO-BE/Pilot/Evaluation/Confirmation |
| Tài liệu tham khảo | `Reference/` (3 bài arXiv nền tảng) |

**Reference – tài liệu tham khảo chính**
- `2506.23749` – Survey LLM Program Repair (định hướng thiết kế: không fine-tune).
- `2607.28871` – Validation Evidence, BSG-VA (cơ sở **Cổng 1**: test FAIL@B, PASS@S).
- `2610.24790` – Refactorings Ripple / phân tích tác động (cơ sở **Cổng 2**).

### Cấu trúc theo hướng dẫn giảng viên (THÔNG BÁO §6)

Thư mục gốc chỉ gồm các **tệp `.md`** và các **thư mục chuẩn hoá**; mọi thành phần khác đã được chuyển vào
đúng mục. Mã nguồn nằm trong `Code/`, nên **chạy lệnh từ `Code/`** (`cd Code`).

- [`Code/`](Code/README.md) — toàn bộ mã nguồn, cấu hình, kiểm thử, dataset đặc tả bug, docker
- [`Experiments/`](Experiments/README.md) — `raw_results/` (kết quả thô), `figures/`; `datasets/`→`Code/benchmark_proxy`, `analysis/`→`Code/eval`
- [`Industrial_Evaluation/`](Industrial_Evaluation/README.md) — Survey, AS-IS, TO-BE, Pilot, Evaluation (ẩn danh), Confirmation (biên bản)
- `Reference/`, `Report/`, `Paper/`, `Presentation/`, `Research/`

**Trạng thái:** công cụ V1.0 hoàn thiện (cài/chạy/tái lập được); RQ1–RQ4 đã đo và kiểm chứng (riêng
GreenNode công bố dạng ẩn danh, pilot ở mức thăm dò). Giới hạn và hướng phát triển: xem `Research/BLUEPRINT.md`.
