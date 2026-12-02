#!/usr/bin/env bash
# Một lượt intake: issue mở có "fixassist" trong tiêu đề → bản vá có bằng chứng → Draft MR + mail người tạo issue.
# Gọi từ tools/shadow_loop.sh (sau lượt shadow). Issue đã xử lý với cùng nội dung thì bỏ qua (results/intake_app/state.json).
# Cần trong .env: GITLAB_TOKEN (api: push nhánh fixassist/* + tạo MR), FIXASSIST_LLM_KEY, BASE_URL, MODEL;
# mail: FIXASSIST_NOTIFY_WEBHOOK/_SECRET, FIXASSIST_NOTIFY_TO, FIXASSIST_EMAIL_DOMAIN (gửi người tạo issue).
# Thêm `--dry-run` vào INTAKE_ARGS để chỉ chạy engine, không push/MR/mail.
set -euo pipefail
cd "$(dirname "$0")/.."
set -a && . ./.env && set +a
echo "== $(date -Is)"
exec .venv/bin/python -m fixassist.ci.intake --config configs/app_fix.yaml \
  --gitlab-url https://gitlab.example.com --project trueid-ocr/ocr/demo-service --target dev ${INTAKE_ARGS:-}
