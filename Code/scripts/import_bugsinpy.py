#!/usr/bin/env python3
"""Owner #6. Chuyển bug BugsInPy → định dạng benchmark của FixAssist (bug.json + test_g.py).

  # chuẩn bị (1 lần, xem benchmark_proxy/README.md):
  git clone https://github.com/soarsmu/BugsInPy benchmark_repos/BugsInPy
  git clone https://github.com/ytdl-org/youtube-dl benchmark_repos/youtube-dl

  python scripts/import_bugsinpy.py --project youtube-dl --ids 1 3 5          # chỉ sinh file
  python scripts/import_bugsinpy.py --project youtube-dl --ids 1 3 5 --check  # sinh + kiểm B/G, xoá bug không đạt

Với mỗi bug:
  - bug.info        → B (buggy_commit_id), G (fixed_commit_id)
  - bug_patch.txt   → files (file nguồn bị sửa, bỏ file test)
  - run_test.sh     → test phát hiện lỗi (dạng unittest `a.b.Class.method` hoặc pytest `path::name`)
  - file test tại G → cắt gọn bằng AST: chỉ giữ test method đó + helper/import nó thực sự dùng,
                      để test không fail ở B chỉ vì import một tên mà B chưa có.
  - issue_text      → lấy từ ISSUES bên dưới (viết tay, mô tả triệu chứng, KHÔNG lộ cách sửa).

--check chặt hơn harness/validate_bug.py: ngoài FAIL@B & PASS@G còn loại bug khi B fail "sai lý do"
(ImportError, lỗi cú pháp, không thu được test nào) vì khi đó test không chứng minh được hành vi lỗi.
"""
from __future__ import annotations
import argparse, ast, json, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# Mô tả triệu chứng ngắn gọn, viết lại từ test/commit gốc. Không nêu vị trí hay cách sửa.
ISSUES: dict[str, dict[int, str]] = {
    "youtube-dl": {
        1: "Bộ lọc match_str xử lý sai trường boolean: 'is_live' vẫn khớp khi is_live=False, "
           "còn '!is_live' lại không khớp khi is_live=False.",
        2: "Phân tích manifest DASH (MPD) làm mất format khi nhiều Representation trùng @id: "
           "chúng bị gộp thành một format thay vì giữ thành các format riêng.",
        3: "unescapeHTML giải mã sai khi có '&' đứng trước một entity: unescapeHTML('&a&quot;') phải là '&a\"'.",
        4: "JSInterpreter lỗi khi mã JS gọi một hàm không có đối số (vd `x()` bên trong hàm khác): "
           "với `function x(){return 2;} function y(a){return x()+a;} function z(){return y(3);}`, "
           "call_function('z') phải trả về 5.",
        5: "unified_timestamp lỗi với ngày giờ có AM/PM dạng 'May 16, 2016 11:15 PM' (kỳ vọng 1463440500).",
        6: "dfxp2srt bị crash khi phụ đề DFXP có dòng thiếu begin/dur hoặc timestamp không hợp lệ; "
           "các dòng đó phải bị bỏ qua. parse_dfxp_time_expr với None/'' phải trả về None (không phải 0.0).",
        7: "js_to_json làm hỏng chuỗi trong nháy kép có chứa nháy đơn được escape (\\'): "
           "'\"The CW\\'s \\'Crazy Ex-Girlfriend\\'\"' phải thành \"The CW's 'Crazy Ex-Girlfriend'\".",
        11: "str_to_int bị lỗi khi đầu vào đã là số nguyên: str_to_int(523) phải trả về 523.",
        12: "Bộ lọc format phủ định theo chuỗi (!=, !^=, !$=, !*=) trong --format không có tác dụng: "
            "vd '[format_id!=abc-cba]' không loại được format abc-cba.",
        13: "urljoin không nhận ra URL tuyệt đối có scheme khác http(s): "
            "urljoin('http://foo.de/a/b/c.txt', 'rtmp://foo.de') phải trả về 'rtmp://foo.de'.",
        15: "js_to_json làm hỏng số thực dạng mũ (vd -3.885780586188048e-16, 4.2e1): kết quả không còn là JSON hợp lệ.",
        16: "dfxp2srt không xử lý được phụ đề DFXP mã hoá khác UTF-8 (vd khai báo encoding UTF-16 trong XML); "
            "hàm phải nhận dữ liệu dạng bytes và trả về SRT dạng unicode.",
        17: "cli_bool_option bị AssertionError khi tham số không có trong params; lẽ ra trả về danh sách rỗng.",
        18: "Với kết quả url_transparent, các trường id, extractor, extractor_key của video bị ghi đè "
            "bởi giá trị của trang ngoài thay vì giữ giá trị do extractor thật trả về.",
        19: "Tên file sinh từ outtmpl bị mở rộng biến môi trường nằm trong metadata: tiêu đề '$PATH' hay '%PATH%' "
            "bị thay bằng giá trị biến môi trường; ngoài ra '%%' trong outtmpl phải ra '%'.",
        20: "get_element_by_attribute không tìm thấy phần tử khi thẻ có thuộc tính không mang giá trị, "
            "vd '<div itemprop=\"author\" itemscope>foo</div>'.",
        23: "js_to_json không xử lý comment dòng '//': js_to_json('{ 0: // comment\\n1 }') không ra JSON hợp lệ.",
        27: "parse_dfxp_time_expr không đọc được timestamp '00:00:01:100' (mili giây ngăn bằng dấu hai chấm), kỳ vọng 1.1.",
        28: "unescapeHTML bị crash (ValueError) với entity số quá lớn như '&#2013266066;'; lẽ ra giữ nguyên chuỗi.",
        29: "unified_strdate trả về chuỗi 'None' thay vì None khi không nhận dạng được định dạng ngày.",
        34: "js_to_json sinh JSON sai khi object lồng nhau dùng key nháy đơn, vd \"{'clip':{'provider':'pseudo'}}\".",
        37: "uppercase_escape lỗi trên Python 3 với chuỗi chứa '\\U0001d550' (kỳ vọng ký tự '𝕐').",
        41: "unified_strdate trả sai với ngày ISO '1968-12-10' (kỳ vọng '19681210').",
        43: "url_basename trả sai khi URL có nhiều cấp thư mục: "
            "'http://media.w3.org/2010/05/sintel/trailer.mp4' phải trả về 'trailer.mp4'.",
    },
}

WRONG_REASON = re.compile(r"ImportError|ModuleNotFoundError|cannot import name|SyntaxError|"
                          r"no tests ran|ERROR collecting|errors during collection")


# ---------------------------------------------------------------- đọc BugsInPy

def read_info(path: Path) -> dict[str, str]:
    """bug.info dạng `key="value"` (có chỗ thừa khoảng trắng: `fixed_commit_id ="..."`)."""
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r'\s*(\w+)\s*=\s*"(.*)"\s*$', line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def patch_files(patch: str) -> list[str]:
    files = re.findall(r"^diff --git a/(\S+) b/\S+", patch, re.M)
    return [f for f in files if f.endswith(".py") and not re.search(r"(^|/)tests?(/|_)|/test_", f)]


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8",
                          check=True).stdout


def exists_at(repo: Path, rev: str, path: str) -> bool:
    return subprocess.run(["git", "-C", str(repo), "cat-file", "-e", f"{rev}:{path}"],
                          capture_output=True).returncode == 0


def parse_tests(run_test: str, repo: Path, G: str) -> list[tuple[str, str | None, str]]:
    """run_test.sh → [(file test, class|None, tên test)]."""
    out = []
    for line in run_test.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        for tok in line.split():
            if "::" in tok:                                     # pytest: path::[Class::]name
                parts = tok.split("::")
                out.append((parts[0], parts[1] if len(parts) == 3 else None, parts[-1]))
            elif re.fullmatch(r"[\w.]+\.test\w*", tok) and "." in tok:   # unittest: pkg.mod.Class.method
                parts = tok.split(".")
                for i in range(len(parts) - 1, 0, -1):
                    f = "/".join(parts[:i]) + ".py"
                    if exists_at(repo, G, f):
                        rest = parts[i:]
                        out.append((f, rest[0] if len(rest) == 2 else None, rest[-1]))
                        break
    return out


# ---------------------------------------------------------------- cắt gọn test bằng AST

def _names(nodes: list[ast.AST]) -> set[str]:
    used = set()
    for n in nodes:
        for x in ast.walk(n):
            if isinstance(x, ast.Name):
                used.add(x.id)
    return used


def _defined(node: ast.stmt) -> set[str]:
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return {node.name}
    if isinstance(node, (ast.Assign, ast.AnnAssign)):
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        return {x.id for t in targets for x in ast.walk(t) if isinstance(x, ast.Name)}
    return set()


def _segment(lines: list[str], node: ast.stmt) -> str:
    start = min([d.lineno for d in getattr(node, "decorator_list", [])] + [node.lineno])
    return "\n".join(lines[start - 1:node.end_lineno])


def _local(alias: ast.alias) -> str:
    return alias.asname or alias.name.split(".")[0]


def extract_test(src: str, tests: list[tuple[str | None, str]], header: str) -> str:
    """Giữ các test được chọn (cùng 1 file) + helper của class + định nghĩa/import cấp module được dùng tới."""
    tree = ast.parse(src)
    lines = src.splitlines()
    keep_cls: dict[str, list[ast.stmt]] = {}       # class → các phần tử giữ lại
    roots: list[ast.AST] = []
    funcs: list[ast.stmt] = []
    for cls, name in tests:
        if cls is None:
            node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
            funcs.append(node)
            roots.append(node)
            continue
        cnode = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls)
        if cls not in keep_cls:
            # helper không phải test (setUp, _helper, thuộc tính class) giữ hết cho an toàn
            keep_cls[cls] = [s for s in cnode.body
                             if not (isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef))
                                     and s.name.startswith("test"))
                             and not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))]
            roots += keep_cls[cls] + cnode.bases + cnode.decorator_list
        m = next(s for s in cnode.body if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef)) and s.name == name)
        keep_cls[cls].append(m)
        roots.append(m)

    # bao đóng: định nghĩa cấp module được dùng → kéo thêm tên mà chúng dùng
    used = _names(roots) | set(keep_cls)
    defs = [n for n in tree.body if _defined(n) and not (isinstance(n, ast.ClassDef) and n.name in keep_cls)
            and n not in funcs]
    chosen: list[ast.stmt] = []
    changed = True
    while changed:
        changed = False
        for n in defs:
            if n not in chosen and _defined(n) & used:
                chosen.append(n)
                used |= _names([n])
                changed = True

    out = [header]
    future = [n for n in tree.body if isinstance(n, ast.ImportFrom) and n.module == "__future__"]
    out += [ast.unparse(n) for n in future]
    for n in tree.body:                              # import (kể cả trong if/try ở cấp module thì bỏ qua)
        if isinstance(n, ast.Import):
            al = [a for a in n.names if _local(a) in used]
            if al:
                out.append(ast.unparse(ast.Import(names=al)))
        elif isinstance(n, ast.ImportFrom) and n.module != "__future__":
            al = [a for a in n.names if (a.asname or a.name) in used or a.name == "*"]
            if al:
                out.append(ast.unparse(ast.ImportFrom(module=n.module, names=al, level=n.level)))
    if "unittest" not in "\n".join(out) and any("unittest" in ast.unparse(b) for b in roots):
        out.append("import unittest")
    for n in tree.body:                              # giữ thứ tự gốc
        if n in chosen:
            out += ["", _segment(lines, n)]
        elif n in funcs:
            out += ["", "", _segment(lines, n)]
        elif isinstance(n, ast.ClassDef) and n.name in keep_cls:
            body = keep_cls[n.name]
            head = lines[min([d.lineno for d in n.decorator_list] + [n.lineno]) - 1: n.body[0].lineno - 1]
            out += ["", ""] + head
            for s in sorted(body, key=lambda s: s.lineno):
                out += [_segment(lines, s), ""]
    return "\n".join(out).rstrip() + "\n"


# ---------------------------------------------------------------- import + check

def import_bug(bip: Path, project: str, bid: int, repo: Path, out_dir: Path) -> Path:
    bdir = bip / "projects" / project / "bugs" / str(bid)
    info = read_info(bdir / "bug.info")
    B, G = info["buggy_commit_id"], info["fixed_commit_id"]
    files = patch_files((bdir / "bug_patch.txt").read_text(encoding="utf-8"))
    tests = parse_tests((bdir / "run_test.sh").read_text(encoding="utf-8"), repo, G)
    if not tests:
        raise ValueError("không đọc được test từ run_test.sh")
    if len({f for f, _, _ in tests}) > 1:
        raise ValueError("test nằm ở nhiều file, chưa hỗ trợ")
    tfile = tests[0][0]
    header = (f"# Trích từ BugsInPy {project} #{bid}: {tfile} tại G={G[:10]}\n"
              f"# Test: {', '.join(((c + '.') if c else '') + n for _, c, n in tests)}")
    test_g = extract_test(git(repo, "show", f"{G}:{tfile}"), [(c, n) for _, c, n in tests], header)
    issue = ISSUES.get(project, {}).get(bid, "TODO: mô tả triệu chứng")
    d = out_dir / f"bip_{project}_{bid}"
    d.mkdir(parents=True, exist_ok=True)
    spec = dict(id=d.name, repo=project, B=B, G=G, files=files, issue_text=issue, test_g="test_g.py")
    (d / "bug.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (d / "test_g.py").write_text(test_g, encoding="utf-8")
    return d


def check_bug(cfg, d: Path) -> tuple[bool, str]:
    from fixassist.gate1_bsg import Worktree, run_tests
    spec = json.loads((d / "bug.json").read_text(encoding="utf-8"))
    res = {}
    for st in ("B", "G"):
        with Worktree(cfg.repo, spec[st]) as wt:
            missing = [f for f in spec["files"] if not (wt / f).exists()]
            if st == "B" and missing:
                return False, f"file nguồn không có ở B: {missing}"
            (wt / "test_fixassist_gold.py").write_text((d / "test_g.py").read_text(encoding="utf-8"), encoding="utf-8")
            res[st] = run_tests(cfg, wt, ["test_fixassist_gold.py"], st)
    if res["B"].passed:
        return False, "test_g PASS ở B (không tái hiện được lỗi)"
    if not res["G"].passed:
        return False, "test_g FAIL ở G: " + res["G"].log_tail[-300:].strip().splitlines()[-1]
    if WRONG_REASON.search(res["B"].log_tail) or res["B"].returncode in (2, 3, 4, 5, 124):
        return False, f"B fail sai lý do (rc={res['B'].returncode}): " + \
            next((l for l in res["B"].log_tail.splitlines() if WRONG_REASON.search(l)), "")[:200]
    todo = " — CHƯA có issue_text" if spec["issue_text"].startswith("TODO") else ""
    return True, f"FAIL@B ({res['B'].seconds}s), PASS@G ({res['G'].seconds}s){todo}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bugsinpy", default="benchmark_repos/BugsInPy")
    ap.add_argument("--project", required=True)
    ap.add_argument("--repo", help="clone repo gốc (mặc định benchmark_repos/<project>)")
    ap.add_argument("--ids", type=int, nargs="+", required=True)
    ap.add_argument("--out", default="benchmark_proxy/bugs")
    ap.add_argument("--check", action="store_true", help="chạy test_g ở B và G, xoá bug không đạt")
    ap.add_argument("--config", help="mặc định configs/bugsinpy_<project>.yaml")
    a = ap.parse_args()
    repo = Path(a.repo or f"benchmark_repos/{a.project}")
    cfg = None
    if a.check:
        from fixassist.config import Config
        cfg = Config.load(a.config or f"configs/bugsinpy_{a.project}.yaml")
    rows = []
    for bid in a.ids:
        d = Path(a.out) / f"bip_{a.project}_{bid}"
        try:
            d = import_bug(Path(a.bugsinpy), a.project, bid, repo, Path(a.out))
            ok, why = check_bug(cfg, d) if cfg else (True, "đã sinh (chưa kiểm)")
        except Exception as e:                    # noqa: BLE001 — báo lý do, chạy tiếp bug khác
            ok, why = False, f"{type(e).__name__}: {e}"
        if not ok and a.check:
            shutil.rmtree(d, ignore_errors=True)
        rows.append((bid, ok, why))
        print(f"{'OK     ' if ok else 'REJECT '} {a.project} #{bid}: {why}", flush=True)
    print(f"\n{sum(ok for _, ok, _ in rows)}/{len(rows)} đạt")
    rej = [r for r in rows if not r[1]]
    if rej:
        print("\n| Bug | Lý do loại |\n|---|---|")
        for bid, _, why in rej:
            print(f"| {a.project} #{bid} | {why.replace('|', '/')} |")


if __name__ == "__main__":
    main()
