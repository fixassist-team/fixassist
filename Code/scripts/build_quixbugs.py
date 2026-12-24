#!/usr/bin/env python3
"""Scaffold QuixBugs (31 chương trình có json_testcases) thành benchmark FixAssist.
- Dựng repo git benchmark_repos/quixbugs: base = tất cả bản BUGGY; mỗi bug 1 commit fix -> G, B = commit trước.
- Mỗi bug: bug.json (B,G,files) + test_g.py (bake literal các testcase mà bản CORRECT pass và bản BUGGY fail).
Chỉ nhận bug thực sự discriminating (buggy fail >=1 case, correct pass các case giữ lại).
Chạy:  git clone https://github.com/jkoppel/QuixBugs <src>
       .venv/bin/python -I scripts/build_quixbugs.py <src>   (mặc định <src> = sandbox/quixbugs_src)
"""
import json, subprocess, sys, types, copy, re, textwrap, signal
from pathlib import Path


class _TO(Exception):
    pass


def _alarm(signum, frame):
    raise _TO()


signal.signal(signal.SIGALRM, _alarm)

ROOT = Path(__file__).resolve().parents[1]          # gốc repo fixassist
SRC  = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "sandbox/quixbugs_src"
REPO = ROOT / "benchmark_repos/quixbugs"
BUGS = ROOT / "benchmark_proxy/bugs"
MAXC = 6   # tối đa testcase bake mỗi bug


def load_cases(name):
    out = []
    for line in (SRC / "json_testcases" / f"{name}.json").read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except Exception:
            continue
        if isinstance(rec, list) and len(rec) == 2 and isinstance(rec[0], list):
            out.append((rec[0], rec[1]))
    return out


def run_func(src, name, args, timeout=3):
    ns = {}
    exec(compile(src, f"<{name}>", "exec"), ns)
    fn = ns.get(name)
    if fn is None:
        raise KeyError(name)
    signal.setitimer(signal.ITIMER_REAL, timeout)
    try:
        res = fn(*copy.deepcopy(args))
        if isinstance(res, types.GeneratorType):
            res = list(res)
        return res
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)


def norm(x):
    if isinstance(x, types.GeneratorType):
        return list(x)
    return x


def pick_cases(buggy_src, correct_src, name, cases):
    """Giữ các case mà correct == expected; cần >=1 case buggy sai (raise/khác)."""
    keep = []
    discriminated = False
    for args, exp in cases:
        try:
            cres = run_func(correct_src, name, args)
        except Exception:
            continue
        if cres != exp and norm(cres) != exp:
            continue  # correct không khớp literal (float/epsilon...) -> bỏ case
        # buggy có sai ở case này không?
        try:
            bres = run_func(buggy_src, name, args)
            bad = (bres != exp and norm(bres) != exp)
        except Exception:
            bad = True
        if bad:
            discriminated = True
        keep.append((args, exp))
        if len(keep) >= MAXC:
            break
    return (keep if discriminated and keep else None)


def issue_text(buggy_src, name):
    m = re.search(r'Input:\s*(.+?)\n\s*Output:\s*(.+?)(?:\n\s*\n|\n\s*Example|""")',
                  buggy_src, re.S)
    if m:
        inp = " ".join(m.group(1).split())[:120]
        out = " ".join(m.group(2).split())[:120]
        return f"Hàm {name} trả về kết quả sai trên một số đầu vào. Input: {inp} Output: {out}"
    return f"Hàm {name} trả về kết quả sai trên một số đầu vào."


def pyrepr(x):
    return repr(x)


def test_code(name, keep):
    lines = [f"from qbugs.{name} import {name}", "import types",
             "def _n(x):",
             "    return list(x) if isinstance(x, types.GeneratorType) else x",
             "", "def test_qb():"]
    for args, exp in keep:
        a = ", ".join(pyrepr(v) for v in args)
        lines.append(f"    assert _n({name}({a})) == {pyrepr(exp)}")
    return "\n".join(lines) + "\n"


def git(*args):
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True)


def head():
    return git("rev-parse", "HEAD").stdout.strip()


def main():
    names = sorted(p.stem for p in (SRC / "json_testcases").glob("*.json"))
    accepted = {}
    for name in names:
        bpath = SRC / "python_programs" / f"{name}.py"
        cpath = SRC / "correct_python_programs" / f"{name}.py"
        if not (bpath.exists() and cpath.exists()):
            continue
        buggy, correct = bpath.read_text(), cpath.read_text()
        try:
            cases = load_cases(name)
        except Exception:
            continue
        keep = pick_cases(buggy, correct, name, cases)
        if keep:
            accepted[name] = (buggy, correct, keep)
    print(f"Chấp nhận {len(accepted)}/{len(names)} chương trình:", ", ".join(accepted))

    # dựng repo
    subprocess.run(["rm", "-rf", str(REPO)])
    (REPO / "qbugs").mkdir(parents=True)
    (REPO / "qbugs" / "__init__.py").write_text("")
    for name, (buggy, _c, _k) in accepted.items():
        (REPO / "qbugs" / f"{name}.py").write_text(buggy)
    git("init", "-q"); git("config", "user.email", "b@b"); git("config", "user.name", "b")
    git("add", "-A"); git("commit", "-qm", "base: all buggy")

    meta = {}
    for name, (_b, correct, keep) in accepted.items():
        B = head()
        (REPO / "qbugs" / f"{name}.py").write_text(correct)
        git("add", "-A"); git("commit", "-qm", f"fix {name}")
        G = head()
        meta[name] = (B, G, keep)

    # ghi bug.json + test_g
    for name, (buggy, _c, _k) in accepted.items():
        B, G, keep = meta[name]
        d = BUGS / f"qb_{name}"
        d.mkdir(parents=True, exist_ok=True)
        (d / "bug.json").write_text(json.dumps({
            "id": f"qb_{name}", "repo": "quixbugs", "B": B, "G": G,
            "files": [f"qbugs/{name}.py"], "issue_text": issue_text(buggy, name)
        }, ensure_ascii=False, indent=2))
        (d / "test_g.py").write_text(test_code(name, keep))
    print(f"Đã ghi {len(accepted)} bug vào {BUGS}/qb_*")
    print("ACCEPTED_LIST=" + ",".join(f"qb_{n}" for n in accepted))


if __name__ == "__main__":
    main()
