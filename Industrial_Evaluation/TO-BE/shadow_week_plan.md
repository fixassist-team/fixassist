# Chạy shadow liên tục một tuần (đánh giá lần 2, P2)

Mục tiêu: có số đo trên quy trình thật sau khi bật bot — số MR được quét, số kết luận evidence/unconfirmed/regressed/no_repro,
nhãn Cổng 2, và ý kiến của người review từng MR.

Điều kiện chạy (không có trên máy chạy thực nghiệm hiện tại, cần người có quyền):
- `GITLAB_TOKEN` quyền `read_api` trên kho dịch vụ, khai trong `.env` (không commit).
- Endpoint LLM (`BASE_URL`, `MODEL`, `FIXASSIST_LLM_KEY`) hoặc `--no-verify` để chỉ chạy Cổng 2.

Cách chạy: `tmux new -s fa_shadow 'bash scripts/shadow_loop.sh'` (vòng lặp 120 giây, chỉ đọc API, không bình luận MR),
hoặc container `docker run ... fixassist-orchestrator` (xem `docker/`).

Sau 7 ngày: `python -m fixassist.ci.shadow --summary-only ...` rồi `python scripts/anon_greennode.py --shadow <thư mục> ...`
để có bảng ẩn danh; ghi ý kiến reviewer theo `docs/interview_guide.md` câu 6–7.

Trạng thái 16/12/2026: chưa chạy (chưa có token GitLab trên máy này).
