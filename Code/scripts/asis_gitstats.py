# Số liệu hiện trạng đếm thật từ lịch sử git của kho dịch vụ (thay cho bảng "ước lượng").
# Dùng: python scripts/asis_gitstats.py <repo> --since 2026-09-01 --until 2026-11-30 --out docs/asis_gitstats
# Ghi: <out>.csv (mỗi MR một dòng) và <out>.md (bảng tổng hợp theo tháng). Chỉ đọc git, không cần GitLab API.
import argparse, collections, csv, re, statistics, subprocess
from datetime import datetime
from pathlib import Path

MR = re.compile(r"See merge request \S+!(\d+)")
FIX = re.compile(r"^(fix|hotfix|bugfix)\b|^\[?fix|sửa lỗi|\bbug\b", re.I)
TEST = re.compile(r"(^|/)(tests?/|test_[^/]*\.py$|[^/]*_test\.py$|conftest\.py$)")
AI = re.compile(r"co-authored-by:[^\n]*(claude|copilot|cursor)|generated with \[?claude", re.I)


def git(repo, *a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, check=True).stdout


def commits(repo, *rng):
    out = git(repo, "log", *rng, "--no-merges", "--format=%x1e%H%x1f%aI%x1f%s", "--name-only")
    bodies = {}
    for rec in git(repo, "log", *rng, "--no-merges", "--format=%H%x1f%B%x1d").split("\x1d"):
        h, _, b = rec.strip("\n").partition("\x1f")
        if h:
            bodies[h] = b
    res = []
    for rec in out.split("\x1e"):
        if not rec.strip():
            continue
        head, _, files = rec.partition("\n")
        sha, d, subj = head.split("\x1f", 2)
        res.append({"sha": sha, "date": datetime.fromisoformat(d), "subject": subj,
                    "files": [f for f in files.splitlines() if f.strip()], "raw": bodies.get(sha, "")})
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("--since", required=True)
    ap.add_argument("--until", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    log = git(a.repo, "log", "--all", "--merges", f"--since={a.since}", f"--until={a.until} 23:59",
              "--format=%H%x1f%cI%x1f%P%x1f%s%x1f%b%x1e")
    seen, rows = set(), []
    for rec in log.split("\x1e"):
        rec = rec.strip("\n")
        if not rec:
            continue
        sha, cdate, parents, subj, body = rec.split("\x1f", 4)
        m = MR.search(body)
        p = parents.split()
        if not m or len(p) < 2 or m.group(1) in seen:
            continue
        seen.add(m.group(1))
        cs = commits(a.repo, f"{p[0]}..{p[1]}")
        merged = datetime.fromisoformat(cdate)
        first = min((c["date"] for c in cs), default=merged)
        tgt = re.search(r"into '([^']+)'", subj)
        rows.append({"mr": int(m.group(1)), "merged": merged.date().isoformat(), "month": merged.strftime("%Y-%m"),
                     "target": tgt.group(1) if tgt else "", "n_commits": len(cs),
                     "lead_hours": round((merged - first).total_seconds() / 3600, 1),
                     "is_fix": int(any(FIX.search(c["subject"]) for c in cs) or bool(re.search(r"\bfix", subj, re.I))),
                     "fix_commits": sum(1 for c in cs if FIX.search(c["subject"])),
                     "fix_with_test": sum(1 for c in cs if FIX.search(c["subject"]) and any(TEST.search(f) for f in c["files"])),
                     "ai_marked": sum(1 for c in cs if AI.search(c["raw"]))})
    rows.sort(key=lambda r: r["mr"])
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.with_suffix(".csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    nm = git(a.repo, "log", "--all", "--no-merges", f"--since={a.since}", f"--until={a.until} 23:59", "--format=%s")
    reverts = sum(1 for s in nm.splitlines() if s.lower().startswith("revert"))
    allc = commits(a.repo, "--all", f"--since={a.since}", f"--until={a.until} 23:59")
    cm = collections.defaultdict(lambda: [0, 0, 0])
    for c in allc:
        k = cm[c["date"].strftime("%Y-%m")]; k[0] += 1
        if FIX.search(c["subject"]):
            k[1] += 1; k[2] += any(TEST.search(f) for f in c["files"])
    by = collections.defaultdict(list)
    for r in rows:
        by[r["month"]].append(r)
    lines = [f"# Số liệu hiện trạng từ git ({a.since} → {a.until})", "",
             f"Nguồn: `git log --all` của kho dịch vụ, MR nhận diện qua dòng `See merge request …!N` của GitLab (mỗi MR đếm một lần). "
             "Không dùng GitLab API nên không có số vòng review.", "",
             "| Tháng | MR đã merge | MR có commit sửa lỗi | Trung vị commit đầu → merge (giờ) | Commit sửa lỗi | ... có sửa/thêm test |",
             "|---|---|---|---|---|---|"]
    for mo in sorted(by):
        rs = by[mo]
        fc = sum(r["fix_commits"] for r in rs); ft = sum(r["fix_with_test"] for r in rs)
        lines.append(f"| {mo} | {len(rs)} | {sum(r['is_fix'] for r in rs)} | {statistics.median(r['lead_hours'] for r in rs):.1f} | {fc} | {ft} ({ft / fc * 100 if fc else 0:.0f}%) |")
    lines += ["", "Mọi commit (không chỉ commit nằm trong MR; nhiều commit được đẩy thẳng hoặc merge cục bộ):", "",
              "| Tháng | Commit (không tính merge) | Commit sửa lỗi | ... có đụng tệp test |", "|---|---|---|---|"]
    for mo in sorted(cm):
        n, f_, t_ = cm[mo]
        lines.append(f"| {mo} | {n} | {f_} ({f_ / n * 100:.0f}%) | {t_} ({t_ / f_ * 100 if f_ else 0:.0f}%) |")
    fc = sum(r["fix_commits"] for r in rows); ft = sum(r["fix_with_test"] for r in rows)
    fx = [r["lead_hours"] for r in rows if r["is_fix"]]
    lines += ["", f"- Tổng: {len(rows)} MR, {sum(r['is_fix'] for r in rows)} MR có commit sửa lỗi; trung vị commit đầu → merge "
              f"{statistics.median(r['lead_hours'] for r in rows):.1f} giờ (MR sửa lỗi: {statistics.median(fx) if fx else 0:.1f} giờ).",
              f"- Commit sửa lỗi nằm trong các MR (đếm theo MR, một commit có thể thuộc nhiều MR): {fc}, trong đó {ft} có đụng tới tệp test.",
              f"- Commit sửa lỗi toàn kho: {sum(v[1] for v in cm.values())}, trong đó {sum(v[2] for v in cm.values())} "
              f"({sum(v[2] for v in cm.values()) / max(1, sum(v[1] for v in cm.values())) * 100:.1f}%) có đụng tới tệp test.",
              f"- Commit revert trong giai đoạn: {reverts}.",
              f"- Commit có dấu AI trong message (Co-Authored-By Claude / Generated with …): {sum(r['ai_marked'] for r in rows)} "
              "(cận dưới; phần lớn công cụ AI không để dấu nên không đo được tỉ lệ bản vá do AI sinh từ git)."]
    out.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
