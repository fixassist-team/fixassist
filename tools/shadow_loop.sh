#!/usr/bin/env bash
# Thay cron (cron của máy không chạy job cho user LDAP): mỗi INTERVAL giây chạy 2 việc nối tiếp:
#   1. shadow_cron.sh  – đọc MR mới: kiểm chứng commit fix + Cổng 2 → mail      (log: results/shadow_lds/cron.log)
#   2. intake_cron.sh  – đọc issue có "fixassist" trong tiêu đề → Draft MR + mail (log: results/intake_lds/cron.log)
#   tmux new-session -d -s fixassist-shadow /data/cuongpt2/fixassist/tools/shadow_loop.sh
#   tmux attach -t fixassist-shadow     # xem;  tmux kill-session -t fixassist-shadow   # dừng
# Không tự sống lại sau khi máy reboot: chạy lại lệnh tmux ở trên. NO_INTAKE=1 → chỉ chạy việc 1.
set -u
cd "$(dirname "$0")/.."
LOG=results/shadow_lds/cron.log
ILOG=results/intake_lds/cron.log
mkdir -p "$(dirname "$LOG")" "$(dirname "$ILOG")"
while true; do
  tools/shadow_cron.sh >> "$LOG" 2>&1 || echo "== $(date -Is) lượt lỗi (exit $?)" >> "$LOG"
  if [ -z "${NO_INTAKE:-}" ]; then
    tools/intake_cron.sh >> "$ILOG" 2>&1 || echo "== $(date -Is) lượt lỗi (exit $?)" >> "$ILOG"
  fi
  tail -n 1 results/shadow_lds/digest.md 2>/dev/null
  sleep "${INTERVAL:-600}"
done
