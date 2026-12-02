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

**Mode** (áp dụng cho cả hai engine): `no-gate` (1 vòng, không cổng) · `gate` (1 vòng + Cổng 1) · `gate+feedback` (tối đa 3 vòng).

## Bắt đầu nhanh
```bash
python3.10 -m venv .venv && source .venv/bin/activate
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

## Verify commit `fix` trên repo thật (bước 0 replay, bước 1 shadow)
Chế độ **verify**: dev đã sửa, bot kiểm chứng. Mỗi commit `fix...` là một bug: B = commit cha, issue = message,
diff của commit thay cho fixer; validator viết check, Cổng 1 chạy repro tại B/S, Cổng 2 trên cùng diff (`fixassist/ci/verify.py`).
```bash
# clone sandbox: repo gốc chỉ bị ĐỌC; replay/shadow từ chối chạy trên repo không có .git/fixassist-sandbox
python -m fixassist.ci.sandbox /path/demo-service ../fixassist_work/app_verify
# bước 0: offline trên commit fix cũ → results/<...>/SUMMARY.md, candidates.csv, <id>/verify.md
python -m fixassist.ci.replay --config configs/app_verify.yaml --rev src/dev --since 2026-08-01 --until 2026-09-28 --limit 30
# bước 1: shadow trên MR thật, chỉ đọc API, không post (cron: tools/shadow_cron.sh)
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
| `eval/`, `tools/`, `benchmark_proxy/`, `run_compare.sh` | metric, benchmark, so sánh engine | #6 |
| `prompts/` | prompt fixer / validator / repair | #2 |
| `docs/` | tài liệu | #2, #7 |

Xem [CONTRIBUTING.md](CONTRIBUTING.md) để biết quy trình làm việc.
