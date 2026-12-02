#!/usr/bin/env bash
# Một lượt shadow cho cron (bước 1): quét MR llm-demo-service → Cổng 2 + verify commit fix → báo riêng, KHÔNG post MR.
#   (cron của máy không chạy job cho user LDAP → dùng tools/shadow_loop.sh trong tmux)
# Cần trong .env: GITLAB_TOKEN (read_api), FIXASSIST_LLM_KEY, BASE_URL, MODEL; tuỳ chọn FIXASSIST_NOTIFY_WEBHOOK,
# và cho webhook chuyển mail: FIXASSIST_NOTIFY_SECRET, FIXASSIST_NOTIFY_TO (luôn nhận, cách nhau dấu phẩy),
# FIXASSIST_EMAIL_DOMAIN (vd vng.com.vn → gửi thêm <username>@domain của người tạo + reviewer từng MR),
# FIXASSIST_EMAIL_MAP (ngoại lệ: "user1=a@x.com,user2=b@y.com").
# Thêm `--no-verify` vào SHADOW_ARGS để chỉ chạy Cổng 2 (không gọi LLM).
set -euo pipefail
cd "$(dirname "$0")/.."
set -a && . ./.env && set +a
echo "== $(date -Is)"
exec .venv/bin/python -m fixassist.ci.shadow --config configs/lds_shadow.yaml \
  --gitlab-url https://code.vng.vn --project trueid-ocr/ocr/llm-demo-service --target dev ${SHADOW_ARGS:-}
