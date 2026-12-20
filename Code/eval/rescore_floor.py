"""Chấm lại các lượt agentic đã chạy với bộ chấm đã sửa lỗi sàn diff thô (đánh giá lần 2, ý 1). Không gọi LLM.

Lỗi cũ: khi bản vá không được đề xuất (luôn đúng ở no-gate), engine agentic trả về diff THÔ của LLM; run_bug chấm
test ẩn bằng Worktree.apply (git apply --cached, không --recount) nên diff sai số dòng / thiếu ngữ cảnh không áp
được và bị tính là "không sửa". Script này lấy đúng diff đã lưu trong JSON của mỗi lượt fixed=False, chuẩn hoá bằng
precheck (git apply → --recount → dựng lại từng hunk, giống engine procedural), rồi chạy lại test ẩn test_g.

Dùng: python eval/rescore_floor.py <thư mục kết quả> --out <thư mục ghi JSON đã chấm lại> \
          --config mc_=configs/mini_claim_glm.yaml --config qb_=configs/quixbugs_glm.yaml \
          --config bip_=configs/bugsinpy_glm.yaml --config gn_=configs/lds.yaml [--bugs-dir gn_=<dir>] [--workers 6]
Ghi: <out>/<engine>/<mode>/<bug>/sN.json (bản sao, cập nhật 'fixed', thêm 'rescore') và <out>/rescore_summary.csv.
"""
import argparse, csv, json, shutil, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fixassist.config import Config  # noqa: E402
from fixassist.schema import BugSpec  # noqa: E402
from fixassist.gate1_bsg import Worktree, run_tests  # noqa: E402
from fixassist.validate.fixed import precheck  # noqa: E402


def rescore(job):
    path, cfg_path, bug_dir = job
    r = json.loads(Path(path).read_text())
    cfg = Config.load(cfg_path)
    bug = BugSpec.load(bug_dir)
    raw = (r.get("patch") or {}).get("diff", "")
    info = {"raw_applies": False, "precheck_error": "", "fixed_after": False}
    with Worktree(cfg.repo, bug.B) as wt:
        info["raw_applies"] = bool(raw.strip()) and Worktree.apply(wt, raw)
    if not info["raw_applies"]:
        pc = precheck(cfg, bug.B, raw)
        if pc.error:
            info["precheck_error"] = pc.error[:200]
            return path, r, info
        diff = pc.diff
    else:
        diff = raw
    with Worktree(cfg.repo, bug.B) as wt:
        if Worktree.apply(wt, diff):
            (wt / "test_fixassist_gold.py").write_text((Path(bug_dir) / bug.test_g).read_text())
            info["fixed_after"] = run_tests(cfg, wt, ["test_fixassist_gold.py"], "S").passed
    return path, r, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--out", required=True)
    ap.add_argument("--config", action="append", required=True, help="tiền tố_id=config.yaml")
    ap.add_argument("--bugs-dir", action="append", default=[], help="tiền tố_id=thư mục lỗi (mặc định theo config)")
    ap.add_argument("--engine", default="agentic")
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    cfgs = dict(x.split("=", 1) for x in a.config)
    bdirs = dict(x.split("=", 1) for x in a.bugs_dir)
    root, out = Path(a.root), Path(a.out)
    jobs, keep = [], []
    for p in sorted(root.glob(f"{a.engine}/*/*/s*.json")):
        bug = p.parent.name
        pre = next((k for k in cfgs if bug.startswith(k)), None)
        if pre is None:
            continue
        r = json.loads(p.read_text())
        dst = out / p.relative_to(root)
        dst.parent.mkdir(parents=True, exist_ok=True)
        if r.get("fixed"):
            shutil.copy(p, dst); keep.append(p)
            continue
        bd = Path(bdirs.get(pre) or Config.load(cfgs[pre]).bugs_dir) / bug
        jobs.append((str(p), cfgs[pre], str(bd)))
    print(f"{len(keep)} lượt đã fixed giữ nguyên, {len(jobs)} lượt fixed=False cần chấm lại", flush=True)
    rows = []
    with ProcessPoolExecutor(a.workers) as ex:
        for i, (path, r, info) in enumerate(ex.map(rescore, jobs), 1):
            p = Path(path)
            r["rescore"] = {**info, "fixed_before": bool(r.get("fixed"))}
            r["fixed"] = bool(info["fixed_after"])
            (out / p.relative_to(root)).write_text(json.dumps(r, ensure_ascii=False, indent=1))
            rows.append({"engine": p.parts[-4], "mode": p.parts[-3], "bug": p.parts[-2], "seed": p.stem,
                         "proposed": r.get("proposed"), **info})
            if i % 20 == 0:
                print(f"[{i}/{len(jobs)}]", flush=True)
    with (out / "rescore_summary.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["engine"])
        w.writeheader(); w.writerows(rows)
    flipped = sum(1 for r in rows if r["fixed_after"])
    print(f"RESCORE_DONE: {flipped}/{len(rows)} lượt fixed=False chuyển thành fixed sau khi chuẩn hoá diff", flush=True)


if __name__ == "__main__":
    main()
