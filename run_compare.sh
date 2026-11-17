#!/usr/bin/env bash
# So sánh engine procedural vs agentic trên mini-claim (5 bug) + BugsInPy youtube-dl (12 bug).
#   bash run_compare.sh                         # mặc định: 2 engine × 3 mode × 1 seed, 4 worker, REASONING_EFFORT=low
#   WORKERS=2 SEEDS=3 bash run_compare.sh       # 2 worker, 3 seed
#   REASONING_EFFORT= bash run_compare.sh       # giữ thinking mặc định của model (chậm hơn ~3 lần)
# Mỗi tổ hợp (bug, engine, mode) là một job; WORKERS job chạy song song (file kết quả khác tên nên không đụng nhau).
# Chạy lại được: job đã đủ file kết quả thì bỏ qua. Xong hết thì tổng hợp bảng.
# Kết quả: results/<bug>/<engine>_<mode>_s<seed>.json; bảng: results_compare/{mini_claim,bugsinpy}.csv
set -u
cd "$(dirname "$0")"
set -a && source .env && set +a
export REASONING_EFFORT="${REASONING_EFFORT-low}"
export SEEDS="${SEEDS:-1}"
WORKERS="${WORKERS:-4}"
ENGINES="${ENGINES:-agentic procedural}"       # agentic trước: job chậm hơn, xếp đầu để các worker xong gần cùng lúc
MODES="${MODES:-gate+feedback gate no-gate}"
export PY=.venv/Scripts/python; [ -x "$PY" ] || PY=python
export LOG=results_compare/compare.log
mkdir -p results_compare

MC="mc_001 mc_004 mc_007 mc_010 mc_012"
BIP=$(for b in 1 2 4 5 11 12 13 15 17 18 20 28; do echo "bip_youtube-dl_$b"; done)

log() { echo "$(date '+%F %T') $*" | tee -a "$LOG"; }

run_job() {    # $1 config, $2 bug, $3 engine, $4 mode; lỗi không làm dừng các job khác
    local cfg=$1 bug=$2 e=$3 m=$4 s out
    for ((s = 0; s < SEEDS; s++)); do
        [ -f "results/$bug/${e}_${m}_s$s.json" ] || break
    done
    if [ "$s" -ge "$SEEDS" ]; then
        log "SKIP $bug $e $m (đã có kết quả)"
        return 0
    fi
    log "RUN  $bug $e $m"
    if out=$("$PY" run.py --config "$cfg" --bug "$bug" --engine "$e" --mode "$m" --seeds "$SEEDS" 2>&1); then
        echo "$out" | grep -E "proposed=" | while read -r line; do log "  $line"; done
    else
        log "FAIL $bug $e $m: $(echo "$out" | tail -3 | tr '\n' ' ')"
    fi
}
export -f log run_job

list_jobs() {
    local e m b
    for e in $ENGINES; do
        for m in $MODES; do
            for b in $MC;  do echo "configs/mini_claim.yaml $b $e $m"; done
            for b in $BIP; do echo "configs/bugsinpy_youtube-dl.yaml $b $e $m"; done
        done
    done
}

log "=== bắt đầu: $(list_jobs | wc -l) job, WORKERS=$WORKERS SEEDS=$SEEDS REASONING_EFFORT='$REASONING_EFFORT' MODEL=$MODEL"
list_jobs | xargs -P "$WORKERS" -L 1 bash -c 'run_job "$@"' _

# bảng tổng hợp theo từng bộ (eval/metrics.py đọc mọi *.json trong thư mục)
summarize() {   # $1 = tên bộ, còn lại = danh sách bug
    local name=$1 b; shift
    rm -rf "results_compare/$name" && mkdir -p "results_compare/$name"
    for b in "$@"; do                           # chỉ seed 0..SEEDS-1: mọi ô cùng số lần chạy
        mkdir -p "results_compare/$name/$b"
        for ((s = 0; s < SEEDS; s++)); do cp results/"$b"/*_s$s.json "results_compare/$name/$b/" 2>/dev/null; done
    done
    "$PY" eval/metrics.py "results_compare/$name" > "results_compare/$name.csv"
    log "bảng $name: results_compare/$name.csv"
    cat "results_compare/$name.csv" | tee -a "$LOG"
}
summarize mini_claim $MC
summarize bugsinpy $BIP
log "=== xong"
