#!/usr/bin/env bash
# Vòng lặp: mỗi chu kỳ chạy 1 lượt SHADOW (đọc MR thật, không post) rồi 1 lượt INTAKE
# (issue "[fixassist]" → Draft MR có bằng chứng). Dừng bằng docker stop (bẫy SIGTERM).
# Secrets + đường dẫn: truyền qua môi trường (docker run --env-file .env) và volume mount.
set -uo pipefail

: "${GITLAB_URL:?can set GITLAB_URL}"
: "${PROJECT:?can set PROJECT}"
: "${TARGET:=dev}"
: "${FIX_CONFIG:=configs/app_fix.yaml}"
: "${SHADOW_CONFIG:=configs/app_shadow.yaml}"
: "${LOOP_SLEEP:=120}"
RUN_SHADOW="${RUN_SHADOW:-1}"
RUN_INTAKE="${RUN_INTAKE:-1}"
EXTRA_ARGS="${EXTRA_ARGS:-}"          # ví dụ: --dry-run

term() { echo "[entrypoint] nhận SIGTERM, dừng sau lượt hiện tại"; STOP=1; }
trap term TERM INT
STOP=0

echo "[entrypoint] project=$PROJECT target=$TARGET sleep=${LOOP_SLEEP}s shadow=$RUN_SHADOW intake=$RUN_INTAKE"
while :; do
  ts=$(date -Is)
  if [ "$RUN_SHADOW" = "1" ]; then
    echo "== $ts shadow =="
    python -m fixassist.ci.shadow --config "$SHADOW_CONFIG" \
      --gitlab-url "$GITLAB_URL" --project "$PROJECT" --target "$TARGET" $EXTRA_ARGS || echo "[shadow] lỗi (bỏ qua lượt)"
  fi
  if [ "$RUN_INTAKE" = "1" ]; then
    echo "== $ts intake =="
    python -m fixassist.ci.intake --config "$FIX_CONFIG" \
      --gitlab-url "$GITLAB_URL" --project "$PROJECT" --target "$TARGET" $EXTRA_ARGS || echo "[intake] lỗi (bỏ qua lượt)"
  fi
  [ "$STOP" = "1" ] && { echo "[entrypoint] thoát."; exit 0; }
  sleep "$LOOP_SLEEP" &
  wait $!
done
