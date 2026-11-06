"""Orchestrator (owner #1). Ví dụ:
python run.py --config configs/proxy.yaml --bug mc_001 --mode gate+feedback
python run.py --config configs/proxy.yaml --all --modes no-gate,gate,gate+feedback --seeds 3
"""
from __future__ import annotations
import argparse, subprocess, time
from pathlib import Path
from fixassist.config import Config
from fixassist.schema import BugSpec, BugResult
from fixassist.agent import propose_patch
from fixassist.gate1_bsg import Worktree, gate1, run_tests
from fixassist.gate2_impact import gate2
from fixassist.ci.report import to_markdown

MODES = ("no-gate", "gate", "gate+feedback")


def git_show(repo: str, commit: str, f: str) -> str:
    return subprocess.run(["git", "-C", repo, "show", f"{commit}:{f}"], capture_output=True, text=True).stdout


def run_bug(cfg: Config, bug_dir: Path, mode: str, seed: int) -> BugResult:
    bug = BugSpec.load(bug_dir)
    t0 = time.time()
    patch = g1 = g2 = None
    feedback = ""
    attempts = cfg.max_attempts if mode == "gate+feedback" else 1
    with Worktree(cfg.repo, bug.B) as wt:
        for k in range(1, attempts + 1):
            patch = propose_patch(cfg, bug, wt, feedback, attempt=k)
            if mode == "no-gate":
                break
            g1 = gate1(cfg, cfg.repo, bug.B, patch.diff, patch.test_code)
            if g1.ok or mode == "gate":
                break
            feedback = g1.feedback
        before = {f: (wt / f).read_text() for f in bug.files}
        after = {}
        if Worktree.apply(wt, patch.diff):
            after = {f: (wt / f).read_text() for f in bug.files if (wt / f).exists()}
            g2 = gate2(wt, before, after, cfg.scope_dirs)
            # chấm ẩn bằng test_g
            (wt / "test_fixassist_gold.py").write_text((bug_dir / bug.test_g).read_text())
            fixed = run_tests(cfg, wt, ["test_fixassist_gold.py"], "S").passed
        else:
            fixed = False
    proposed = (mode == "no-gate") or bool(g1 and g1.ok)
    return BugResult(bug_id=bug.id, mode=mode, seed=seed, patch=patch, gate1=g1, gate2=g2, fixed=fixed,
                     proposed=proposed, seconds=round(time.time() - t0, 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--bug")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--mode", default="gate+feedback", choices=MODES)
    ap.add_argument("--modes")
    ap.add_argument("--seeds", type=int, default=1)
    a = ap.parse_args()
    cfg = Config.load(a.config)
    bugs = sorted(Path(cfg.bugs_dir).iterdir()) if a.all else [Path(cfg.bugs_dir) / a.bug]
    modes = a.modes.split(",") if a.modes else [a.mode]
    for b in bugs:
        for m in modes:
            for s in range(a.seeds):
                r = run_bug(cfg, b, m, s)
                out = Path(cfg.results_dir) / b.name / f"{m}_s{s}.json"
                r.save(out)
                out.with_suffix(".md").write_text(to_markdown(r))
                print(f"{b.name} {m} s{s}: proposed={r.proposed} fixed={r.fixed} role={r.gate1 and r.gate1.role} "
                      f"risk={r.gate2 and r.gate2.label}")


if __name__ == "__main__":
    main()
