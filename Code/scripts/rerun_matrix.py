# Chạy lại ma trận (lỗi × chế độ × lượt) song song, mỗi ô một tiến trình run.py; bỏ qua ô đã có kết quả, thử lại 1 lần nếu lỗi.
# Dùng: python scripts/rerun_matrix.py --config configs/mini_claim_glm_v3.yaml --prefix mc_ --engine agentic \
#           --modes no-gate,gate,gate+feedback --seeds 2 --workers 8
import argparse, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fixassist.config import Config  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--prefix", required=True, help="tiền tố id lỗi, vd mc_, qb_, bip_, gn_")
    ap.add_argument("--engine", default="agentic")
    ap.add_argument("--modes", required=True)
    ap.add_argument("--seeds", type=int, default=2)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--reverse", action="store_true", help="chạy từ cuối danh sách (chạy song song với một driver chạy xuôi)")
    a = ap.parse_args()
    cfg = Config.load(a.config)
    bugs = sorted(p.name for p in Path(cfg.bugs_dir).iterdir() if p.name.startswith(a.prefix))
    res = Path(cfg.results_dir)
    logs = res / "_logs"
    logs.mkdir(parents=True, exist_ok=True)
    tasks = [(b, m, s) for b in bugs for m in a.modes.split(",") for s in range(a.seeds)
             if not (res / b / f"{a.engine}_{m}_s{s}.json").exists()]
    if a.reverse:
        tasks.reverse()
    print(f"{len(bugs)} lỗi, {len(tasks)} ô cần chạy, {a.workers} luồng", flush=True)

    def one(t):
        b, m, s = t
        log = logs / f"{b}_{a.engine}_{m}_s{s}.log"
        if (res / b / f"{a.engine}_{m}_s{s}.json").exists() or log.exists():
            return f"SKIP {b} {m} s{s} (đã có / đang chạy)"
        for k in range(2):
            with log.open("a") as f:
                r = subprocess.run([sys.executable, "run.py", "--config", a.config, "--bug", b, "--engine", a.engine,
                                    "--mode", m, "--seeds", "1", "--seed-offset", str(s), "-v"], stdout=f, stderr=subprocess.STDOUT)
            if r.returncode == 0 and (res / b / f"{a.engine}_{m}_s{s}.json").exists():
                return f"OK   {b} {m} s{s}"
            time.sleep(5)
        return f"FAIL {b} {m} s{s} (xem {log})"

    with ThreadPoolExecutor(a.workers) as ex:
        for i, msg in enumerate(ex.map(one, tasks), 1):
            print(f"[{i}/{len(tasks)}] {msg}", flush=True)
    print("MATRIX_DONE", flush=True)


if __name__ == "__main__":
    main()
