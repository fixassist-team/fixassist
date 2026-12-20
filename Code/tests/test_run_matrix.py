import importlib.util, json
from pathlib import Path

spec = importlib.util.spec_from_file_location("run_matrix", Path(__file__).resolve().parents[1] / "eval" / "run_matrix.py")
rm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rm)


def _res(fixed, role=None, label=None, tokens=100, seconds=2.0):
    return {"fixed": fixed, "seconds": seconds, "patch": {"tokens": tokens},
            "gate1": {"role": role} if role else None, "gate2": {"label": label} if label else None}


def _put(out: Path, engine, mode, bug, seed, d):
    p = out / engine / mode / bug / f"s{seed}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d), encoding="utf-8")


def test_aggregate_rates_over_seeds(tmp_path):
    _put(tmp_path, "procedural", "gate", "mc_001", 0, _res(True, "bug_discriminating", "LOW", 100, 2.0))
    _put(tmp_path, "procedural", "gate", "mc_001", 1, _res(False, "error", None, 300, 4.0))
    _put(tmp_path, "procedural", "gate", "mc_001", 2, {"error": "RuntimeError()", "seconds": 0.0})
    _put(tmp_path, "procedural", "no-gate", "mc_001", 0, _res(True, None, "HIGH"))
    rows = {(r["mode"], r["bug"]): r for r in rm.aggregate(tmp_path)}
    g = rows[("gate", "mc_001")]
    assert (g["fix_rate"], g["pct_bug_discriminating"], g["pct_HIGH"]) == ("0.500", "0.500", "0.000")
    assert (g["tokens"], g["n"], g["n_error"]) == (200, 3, 1)
    ng = rows[("no-gate", "mc_001")]
    assert ng["pct_bug_discriminating"] == "" and ng["pct_HIGH"] == "1.000"


def test_write_csv_columns(tmp_path):
    _put(tmp_path, "procedural", "gate", "mc_001", 0, _res(True, "bug_discriminating", "LOW"))
    out = tmp_path / "m.csv"
    rm.write_csv(rm.aggregate(tmp_path), str(out))
    header = out.read_text(encoding="utf-8").splitlines()[0].split(",")
    assert header[:8] == ["engine", "mode", "bug", "fix_rate", "pct_bug_discriminating", "pct_HIGH", "tokens", "seconds"]


def test_select_bugs(tmp_path):
    for n in ("mc_001", "mc_002", "bip_youtube-dl_1", "no_json"):
        (tmp_path / n).mkdir()
        if n != "no_json":
            (tmp_path / n / "bug.json").write_text("{}")
    assert [d.name for d in rm.select_bugs(tmp_path, ["mc_*"])] == ["mc_001", "mc_002"]
    assert len(rm.select_bugs(tmp_path, [])) == 3
