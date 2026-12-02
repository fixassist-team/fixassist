#!/usr/bin/env bash
# Thay cron (cron của máy không chạy job cho user LDAP): gọi shadow_cron.sh mỗi INTERVAL giây.
#   tmux new-session -d -s fixassist-shadow /data/cuongpt2/fixassist/tools/shadow_loop.sh
#   tmux attach -t fixassist-shadow     # xem;  tmux kill-session -t fixassist-shadow   # dừng
# Không tự sống lại sau khi máy reboot: chạy lại lệnh tmux ở trên.
set -u
cd "$(dirname "$0")/.."
LOG=results/shadow_lds/cron.log
mkdir -p "$(dirname "$LOG")"
while true; do
  tools/shadow_cron.sh >> "$LOG" 2>&1 || echo "== $(date -Is) lượt lỗi (exit $?)" >> "$LOG"
  tail -n 1 results/shadow_lds/digest.md 2>/dev/null
  sleep "${INTERVAL:-600}"
done
