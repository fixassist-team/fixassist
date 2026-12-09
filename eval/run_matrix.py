"""Owner #6 (issue #26). Chạy ma trận engine × mode × bug × seed rồi xuất một CSV để ra bảng số MVP.

    python eval/run_matrix.py --engines procedural --modes no-gate,gate,gate+feedback \
        --bugs "mc_*" "bip_*" --seeds 1 --out results/matrix --csv results/matrix.csv

Mỗi bug tự chọn config theo trường `repo` trong bug.json (mini-claim / youtube-dl / toy-claim), nên chạy chung
được bug của nhiều repo. LLM lấy từ config (`${BASE_URL}`, `${MODEL}`, key ở biến `FIXASSIST_LLM_KEY`), mỗi người
dùng LLM riêng: vd Ollama `BASE_URL=http://localhost:11434/v1 MODEL=qwen2.5-coder:14b` (localhost không cần key).

Kết quả từng lượt lưu ở `<out>/<engine>/<mode>/<bug>/s<seed>.json`; lượt đã có file thì bỏ qua (chạy tiếp được khi
bị ngắt). `--csv-only` chỉ gộp lại CSV từ thư mục `--out`, không gọi LLM.
"""
from __future__ import annotations
import argparse, csv, fnmatch, inspect, json, os, subprocess, sys, time, traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENGINES = ("procedural", "agentic")
MODES = ("no-gate", "gate", "gate+feedback", "gate+resample")
REPO_CONFIGS = {"mini-claim": "configs/mini_claim.yaml",
                "youtube-dl": "configs/bugsinpy_youtube-dl.yaml",
                "toy-claim": "configs/proxy.yaml"}
COLUMNS = ["engine", "mode", "bug", "fix_rate", "pct_bug_discriminating", "pct_HIGH", "tokens", "seconds",
           "n", "n_error"]


def _ensure_utf8() -> None:
    """bug.json/test_g.py có tiếng Việt, mà code đọc bằng read_text() không ghi encoding → trên Windows (cp1252)
    sẽ lỗi. Chạy lại chính script ở UTF-8 mode thay vì bắt mọi người nhớ đặt PYTHONUTF8=1."""
    if not sys.flags.utf8_mode:
        sys.exit(subprocess.call([sys.executable, "-X", "utf8", *sys.argv]))


def select_bugs(bugs_dir: Path, patterns: list[str]) -> list[Path]:
    dirs = sorted(d for d in bugs_dir.iterdir() if (d / "bug.json").exists())
    pats = patterns or ["*"]
    return [d for d in dirs if any(fnmatch.fnmatch(d.name, p) for p in pats)]


def load_config(repo: str, overrides: dict[str, str], cache: dict):
    from fixassist.config import Config
    path = overrides.get(repo) or REPO_CONFIGS.get(repo)
    if path is None:
        raise SystemExit(f"không có config cho repo '{repo}': thêm --config {repo}=configs/<file>.yaml")
    if path not in cache:
        cfg = Config.load(ROOT / path)
        for attr in ("repo", "python", "bugs_dir"):        # đường dẫn tương đối tính từ gốc fixassist
            v = getattr(cfg, attr)
            if v not in ("python", "python3") and not Path(v).is_absolute():
                setattr(cfg, attr, str(ROOT / v))
        if "${" in cfg.llm.base_url or "${" in cfg.llm.model:
            raise SystemExit(f"{path}: chưa đặt biến môi trường cho LLM ({cfg.llm.base_url}, {cfg.llm.model}). "
                             "Vd: BASE_URL=http://localhost:11434/v1 MODEL=qwen2.5-coder:14b")
        cache[path] = cfg
    return cache[path]


def run_one(cfg, bug_dir: Path, engine: str, mode: str, seed: int):
    """Gọi run.run_bug. Khi run.py có tham số `engine` (issue #agent) thì truyền vào; trước đó chỉ có
    engine procedural (mode no-gate/gate/gate+feedback của run.py hiện tại)."""
    import run
    if "engine" in inspect.signature(run.run_bug).parameters:
        return run.run_bug(cfg, bug_dir, engine=engine, mode=mode, seed=seed)
    if engine != "procedural":
        raise NotImplementedError(f"run.py chưa hỗ trợ --engine {engine} (chờ issue #agent)")
    return run.run_bug(cfg, bug_dir, mode, seed)


def run_matrix(a) -> None:
    sys.path.insert(0, str(ROOT))
    os.chdir(ROOT)
    overrides = dict(kv.split("=", 1) for kv in a.config)
    bugs = select_bugs(ROOT / a.bugs_dir, a.bugs)
    if a.limit:
        bugs = bugs[:a.limit]
    plan = [(e, m, b, s) for e in a.engines for m in a.modes for b in bugs for s in range(a.seeds)]
    print(f"{len(bugs)} bug × {len(a.engines)} engine × {len(a.modes)} mode × {a.seeds} seed = {len(plan)} lượt",
          flush=True)
    cache: dict = {}
    unsupported: set[str] = set()
    for i, (engine, mode, bug_dir, seed) in enumerate(plan, 1):
        out = Path(a.out) / engine / mode / bug_dir.name / f"s{seed}.json"
        if engine in unsupported or (out.exists() and not a.force):
            continue
        repo = json.loads((bug_dir / "bug.json").read_text(encoding="utf-8"))["repo"]
        cfg = load_config(repo, overrides, cache)
        t0 = time.time()
        try:
            r = run_one(cfg, bug_dir, engine, mode, seed)
        except NotImplementedError as e:
            print(f"BỎ QUA engine {engine}: {e}", flush=True)
            unsupported.add(engine)
            continue
        except KeyboardInterrupt:
            raise
        except Exception as e:  # lỗi LLM/mạng/parse: ghi lại để không chạy lại vô hạn, tính vào n_error
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps({"bug_id": bug_dir.name, "engine": engine, "mode": mode, "seed": seed,
                                       "error": f"{e!r}", "trace": traceback.format_exc()[-3000:],
                                       "seconds": round(time.time() - t0, 1)}, ensure_ascii=False, indent=2),
                           encoding="utf-8")
            print(f"[{i}/{len(plan)}] {engine} {mode} {bug_dir.name} s{seed}: ERROR {e!r}", flush=True)
            continue
        r.save(out)
        d = json.loads(out.read_text(encoding="utf-8"))
        d["engine"] = engine
        out.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[{i}/{len(plan)}] {engine} {mode} {bug_dir.name} s{seed}: fixed={r.fixed} "
              f"role={r.gate1 and r.gate1.role} risk={r.gate2 and r.gate2.label} "
              f"tokens={r.patch and r.patch.tokens} {r.seconds}s", flush=True)


def _rate(xs: list[bool]) -> str:
    return f"{sum(xs) / len(xs):.3f}" if xs else ""


def aggregate(out_dir: Path) -> list[dict]:
    """Gộp các file s<seed>.json thành 1 dòng / (engine, mode, bug); trung bình qua seed.
    Lượt lỗi (exception) chỉ tính vào n_error, không vào các tỉ lệ. pct_bug_discriminating để trống khi mode
    không chạy Cổng 1 (no-gate)."""
    groups: dict[tuple, list[dict]] = {}
    for p in sorted(out_dir.glob("*/*/*/s*.json")):
        engine, mode, bug = p.parts[-4:-1]
        groups.setdefault((engine, mode, bug), []).append(json.loads(p.read_text(encoding="utf-8")))
    rows = []
    for (engine, mode, bug), rs in sorted(groups.items()):
        ok = [r for r in rs if "error" not in r]
        g1 = [r["gate1"]["role"] == "bug_discriminating" for r in ok if r.get("gate1")]
        rows.append({
            "engine": engine, "mode": mode, "bug": bug,
            "fix_rate": _rate([bool(r["fixed"]) for r in ok]),
            "pct_bug_discriminating": _rate(g1),
            "pct_HIGH": _rate([bool(r.get("gate2")) and r["gate2"]["label"] == "HIGH" for r in ok]),
            "tokens": round(sum((r.get("patch") or {}).get("tokens", 0) for r in ok) / len(ok)) if ok else "",
            "seconds": f"{sum(r['seconds'] for r in rs) / len(rs):.1f}",
            "n": len(rs), "n_error": len(rs) - len(ok),
        })
    return rows


def write_csv(rows: list[dict], path: str) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)


def print_summary(rows: list[dict]) -> None:
    """Bảng tóm tắt engine × mode (trung bình đều theo bug) để xem nhanh."""
    by: dict[tuple, list[dict]] = {}
    for r in rows:
        by.setdefault((r["engine"], r["mode"]), []).append(r)

    def avg(rs, k):
        xs = [float(r[k]) for r in rs if r[k] != ""]
        return f"{sum(xs) / len(xs):.3f}" if xs else "-"
    print(f"\n{'engine':<11} {'mode':<14} {'bugs':>4} {'fix':>6} {'disc':>6} {'HIGH':>6} {'tokens':>7} {'sec':>6} err")
    for (e, m), rs in sorted(by.items()):
        print(f"{e:<11} {m:<14} {len(rs):>4} {avg(rs, 'fix_rate'):>6} {avg(rs, 'pct_bug_discriminating'):>6} "
              f"{avg(rs, 'pct_HIGH'):>6} {avg(rs, 'tokens').split('.')[0]:>7} {avg(rs, 'seconds')[:-2]:>6} "
              f"{sum(r['n_error'] for r in rs)}")


def main() -> None:
    _ensure_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--engines", default="procedural", help=f"phẩy ngăn cách, trong {ENGINES}")
    ap.add_argument("--modes", default=",".join(MODES), help=f"phẩy ngăn cách, trong {MODES}")
    ap.add_argument("--bugs", nargs="*", default=[], help="tên/glob thư mục bug, vd mc_* bip_*; mặc định: tất cả")
    ap.add_argument("--limit", type=int, default=0, help="chỉ lấy N bug đầu sau khi lọc")
    ap.add_argument("--seeds", type=int, default=1)
    ap.add_argument("--bugs-dir", default="benchmark_proxy/bugs")
    ap.add_argument("--config", action="append", default=[], metavar="REPO=PATH",
                    help="đổi config cho một repo, vd mini-claim=configs/local_mini_claim.yaml")
    ap.add_argument("--out", default="results/matrix")
    ap.add_argument("--csv", default="results/matrix.csv")
    ap.add_argument("--force", action="store_true", help="chạy lại cả lượt đã có kết quả")
    ap.add_argument("--csv-only", action="store_true", help="không chạy, chỉ gộp CSV từ --out")
    a = ap.parse_args()
    a.engines = [e for e in a.engines.split(",") if e]
    a.modes = [m for m in a.modes.split(",") if m]
    bad = [e for e in a.engines if e not in ENGINES] + [m for m in a.modes if m not in MODES]
    if bad:
        ap.error(f"engine/mode không hợp lệ: {bad}")
    os.chdir(ROOT)
    if not a.csv_only:
        run_matrix(a)
    rows = aggregate(Path(a.out))
    write_csv(rows, a.csv)
    print_summary(rows)
    print(f"\n{len(rows)} dòng → {a.csv}")


if __name__ == "__main__":
    main()
