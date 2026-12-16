# Bảng ẩn danh cho dữ liệu GreenNode (đánh giá lần 2): replay, shadow và 14 lỗi của RQ1–RQ2.
# Chỉ xuất số đếm và nhãn kết luận; không xuất mã, message commit, tên tệp hay id commit nội bộ.
# Dùng: python tools/anon_greennode.py --repo <clone llm-demo-service> --replay <replay_lds> --shadow <shadow_history>
#           --bugs <sandbox/bugs> --runs agentic=<kết quả agentic đã chấm lại> --runs procedural=<kết quả procedural> --out results_greennode
import argparse, collections, csv, json, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fixassist.ci.replay import load_result  # noqa: E402
from fixassist.ci.verify import verdict  # noqa: E402

KIND = [("crash", r"crash|exception|lỗi import|error import|none|keyerror"), ("tiền/số", r"tiền|amount|parse|làm tròn|round|decimal"),
        ("schema/tên trường", r"schema|field|rename|tên|key"), ("logic nghiệp vụ", r".")]


def numstat(repo, sha):
    out = subprocess.run(["git", "-C", repo, "show", "--numstat", "--format=", sha], capture_output=True, text=True).stdout
    files = [l.split("\t") for l in out.splitlines() if l.count("\t") == 2]
    py = [f for f in files if f[2].endswith(".py")]
    return len(py), sum(int(a) + int(d) for a, d, _ in py if a.isdigit() and d.isdigit())


def kind(text):
    t = text.lower()
    return next(k for k, pat in KIND if re.search(pat, t))


def write(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--replay", required=True)
    ap.add_argument("--shadow", required=True)
    ap.add_argument("--bugs", required=True)
    ap.add_argument("--runs", action="append", default=[], help="engine=thư mục kết quả <engine>/<mode>/<bug>/sN.json")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)

    rows = []
    for i, d in enumerate(sorted(p for p in Path(a.replay).iterdir() if (p / "verify.json").exists()), 1):
        r = load_result(d / "verify.json")
        raw = json.loads((d / "verify.json").read_text())
        bug = json.loads((d / "bug.json").read_text())
        nf, nl = numstat(a.repo, bug["G"])
        rows.append({"id": f"R{i:02d}", "loai": kind(bug.get("issue_text", "")), "so_tep_py": nf, "so_dong_py": nl,
                     "ket_luan": verdict(r), "cong2": (raw.get("gate2") or {}).get("label", "-"),
                     "token": (raw.get("patch") or {}).get("tokens", 0), "giay": raw.get("seconds", 0)})
    write(out / "replay_anon.csv", rows)
    cand = list(csv.DictReader((Path(a.replay) / "candidates.csv").open(encoding="utf-8")))
    skip = collections.Counter(re.split(r"\s*[(:]", r["skip"])[0].strip() if r["skip"] else "đã chạy" for r in cand)
    rep = collections.Counter(r["ket_luan"] for r in rows)

    srows = []
    for i, d in enumerate(sorted(p for p in (Path(a.shadow) / "verify").iterdir() if (p / "verify.json").exists()), 1):
        r = load_result(d / "verify.json")
        raw = json.loads((d / "verify.json").read_text())
        srows.append({"id": f"S{i:02d}", "ket_luan": verdict(r), "cong2": (raw.get("gate2") or {}).get("label", "-"),
                      "token": (raw.get("patch") or {}).get("tokens", 0), "giay": raw.get("seconds", 0)})
    write(out / "shadow_anon.csv", srows)
    sh = collections.Counter(r["ket_luan"] for r in srows)

    runs = dict(x.split("=", 1) for x in a.runs)
    grows = []
    for i, bd in enumerate(sorted(p for p in Path(a.bugs).iterdir() if p.name.startswith("gn_")), 1):
        bug = json.loads((bd / "bug.json").read_text())
        nf, nl = numstat(a.repo, bug["G"])
        row = {"id": f"G{i:02d}", "loai": kind(bug.get("issue_text", "")), "so_tep_py": nf, "so_dong_py": nl}
        for eng, root in runs.items():
            for mode in ("no-gate", "gate", "gate+feedback", "gate+resample"):
                fs = sorted(Path(root).glob(f"{eng}/{mode}/{bd.name}/s*.json"))
                rs = [json.loads(f.read_text()) for f in fs]
                row[f"{eng}_{mode}"] = f"{sum(bool(r.get('fixed')) for r in rs)}/{len(rs)} fix, {sum(bool(r.get('proposed')) for r in rs)} đề xuất" if rs else ""
        grows.append(row)
    write(out / "greennode_bugs_anon.csv", grows)

    md = ["# GreenNode — bảng ẩn danh (sinh bằng tools/anon_greennode.py)", "",
          "Không chứa mã, message commit, tên tệp hay id commit nội bộ; id R/S/G là mã ẩn danh theo thứ tự.", "",
          f"## Replay: {len(cand)} commit fix trong khoảng, chạy {len(rows)}", "",
          "| Kết luận | Số commit |", "|---|---|"] + [f"| {k} | {v} |" for k, v in rep.most_common()] + [
          "", "Lý do bỏ qua: " + "; ".join(f"{k}: {v}" for k, v in skip.most_common() if k != "đã chạy"), "",
          f"## Shadow: {len(srows)} commit fix trên MR đã merge", "", "| Kết luận | Số commit |", "|---|---|"] + [
          f"| {k} | {v} |" for k, v in sh.most_common()] + ["", "Chi tiết từng dòng: replay_anon.csv, shadow_anon.csv, greennode_bugs_anon.csv."]
    (out / "README.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
