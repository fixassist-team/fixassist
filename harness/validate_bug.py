"""Owner #4. Kiểm tra bug hợp lệ: test_g FAIL@B và PASS@G.
python harness/validate_bug.py --config configs/proxy.yaml benchmark_proxy/bugs/mc_001
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fixassist.config import Config
from fixassist.schema import BugSpec
from fixassist.gate1_bsg import Worktree, run_tests

ap = argparse.ArgumentParser(); ap.add_argument("--config", required=True); ap.add_argument("bug_dirs", nargs="+")
a = ap.parse_args(); cfg = Config.load(a.config); bad = 0
for d in map(Path, a.bug_dirs):
    bug = BugSpec.load(d); res = {}
    for st, c in (("B", bug.B), ("G", bug.G)):
        with Worktree(cfg.repo, c) as wt:
            (wt / "test_fixassist_gold.py").write_text((d / bug.test_g).read_text(encoding="utf-8"), encoding="utf-8")
            res[st] = run_tests(cfg, wt, ["test_fixassist_gold.py"], st)
    ok = (not res["B"].passed) and res["G"].passed
    bad += not ok
    print(f"{'VALID  ' if ok else 'INVALID'} {bug.id}: B={'PASS' if res['B'].passed else 'FAIL'} G={'PASS' if res['G'].passed else 'FAIL'}")
sys.exit(1 if bad else 0)
