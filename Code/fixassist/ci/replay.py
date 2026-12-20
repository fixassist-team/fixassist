"""Bước 0: chạy verify offline trên các commit `fix` cũ, đo trước khi đụng tới MR thật.

  python -m fixassist.ci.replay --config configs/lds_verify.yaml --rev src/dev --since 2026-08-01 --until 2026-09-28 --limit 30
  python -m fixassist.ci.replay --config configs/lds_verify.yaml --summary-only      # chỉ tổng hợp lại kết quả đã có

Ghi: <results_dir>/candidates.csv (mọi commit fix + lý do bỏ qua), <results_dir>/<id>/verify.{json,md}, SUMMARY.md.
Commit đã có verify.json thì bỏ qua (chạy lại an toàn sau khi ngắt giữa chừng).
"""
from __future__ import annotations
import argparse, csv, json, logging, sys
from collections import Counter
from pathlib import Path
from ..config import Config
from ..schema import BugResult, Gate1Result, GeneratedCheck, Gate2Result, ImpactItem, Patch, TestRun
from .commits import commit_bug, commit_diff, fix_commits
from .sandbox import ensure_sandbox
from .verify import VERDICTS, verdict, verify, verify_markdown

log = logging.getLogger(__name__)


def load_result(path: Path) -> BugResult:
    d = json.loads(path.read_text(encoding="utf-8"))
    runs = lambda xs: [TestRun(**x) for x in xs]
    d["patch"] = Patch(**d["patch"]) if d["patch"] else None
    d["gate1"] = Gate1Result(**{**d["gate1"], "runs": runs(d["gate1"]["runs"])}) if d["gate1"] else None
    d["gate2"] = Gate2Result(**{**d["gate2"], "items": [ImpactItem(**i) for i in d["gate2"]["items"]]}) \
        if d["gate2"] else None
    d["checks"] = [GeneratedCheck(**{**c, "runs": runs(c["runs"])}) for c in d.get("checks", [])]
    return BugResult(**d)


def summarize(out: Path) -> str:
    rows = list(csv.DictReader((out / "candidates.csv").open(encoding="utf-8"))) if (out / "candidates.csv").exists() else []
    subj = {r["id"]: r["subject"] for r in rows}
    results = sorted((load_result(p) for p in out.glob("*/verify.json")), key=lambda r: r.bug_id)
    cnt = Counter(verdict(r) for r in results)
    n = len(results) or 1
    lines = ["# Replay verify trên commit `fix`", "",
             f"- Commit `fix` trong khoảng: {len(rows)}; bỏ qua: {sum(1 for r in rows if r['skip'])}; "
             f"đã chạy: {len(results)}",
             f"- Token trung bình: {sum(r.patch.tokens for r in results if r.patch) // n:,}; "
             f"thời gian trung bình: {sum(r.seconds for r in results) / n:.0f}s", "",
             "| Kết luận | Số commit | Tỉ lệ |", "|---|---|---|"]
    lines += [f"| {VERDICTS[k]} | {cnt[k]} | {cnt[k] / n:.0%} |" for k in VERDICTS]
    skips = Counter(r["skip"].split(":")[0].split("(")[0].strip() for r in rows if r["skip"])
    if skips:
        lines += ["", "## Lý do bỏ qua", ""] + [f"- {k}: {v}" for k, v in skips.most_common()]
    lines += ["", "## Cần người xem tay", "",
              "Commit `unconfirmed`/`regressed`: đọc test repro trong verify.md, quyết định commit sai hay test sai.", ""]
    for r in results:
        if verdict(r) in ("unconfirmed", "regressed"):
            lines.append(f"- [ ] `{r.bug_id}` {subj.get(r.bug_id, '')} → [{r.bug_id}/verify.md]({r.bug_id}/verify.md)")
    lines += ["", "## Từng commit", "", "| Commit | Kết luận | Cổng 2 | Tokens | Giây |", "|---|---|---|---|---|"]
    for r in results:
        lines.append(f"| `{r.bug_id}` {subj.get(r.bug_id, '')[:70]} | {verdict(r)} | "
                     f"{r.gate2.label if r.gate2 else '-'} | {r.patch.tokens if r.patch else 0:,} | {r.seconds} |")
    text = "\n".join(lines) + "\n"
    (out / "SUMMARY.md").write_text(text, encoding="utf-8")
    return text


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Verify offline trên commit fix cũ (bước 0).")
    p.add_argument("--config", required=True)
    p.add_argument("--rev", default="HEAD", help="nhánh/khoảng commit, vd src/dev hoặc A..B")
    p.add_argument("--since", default="")
    p.add_argument("--until", default="")
    p.add_argument("--limit", type=int, default=30, help="số commit tối đa được chạy (mới nhất trước)")
    p.add_argument("--max-lines", type=int, default=150, help="bỏ commit có diff .py lớn hơn")
    p.add_argument("--summary-only", action="store_true")
    p.add_argument("-v", "--verbose", action="count", default=0)
    a = p.parse_args(argv)
    if a.verbose:
        logging.basicConfig(level=logging.DEBUG if a.verbose > 1 else logging.INFO,
                            format="%(asctime)s %(name)s: %(message)s", datefmt="%H:%M:%S")
        for n in ("httpx", "httpcore", "openai", "anthropic", "langsmith"):
            logging.getLogger(n).setLevel(logging.WARNING)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    cfg = Config.load(a.config)
    out = Path(cfg.results_dir)
    if a.summary_only:
        print(summarize(out))
        return 0
    ensure_sandbox(cfg.repo)
    out.mkdir(parents=True, exist_ok=True)

    todo, rows = [], []
    for c in reversed(fix_commits(cfg.repo, a.rev, a.since, a.until)):           # mới nhất trước
        bug, skip = commit_bug(cfg.repo, c, Path(cfg.repo).name, a.max_lines)
        if bug and len(todo) >= a.limit:
            skip = "ngoài --limit"
        rows.append(dict(id=f"fix_{c.sha[:8]}", date=c.date, author=c.author, subject=c.subject, skip=skip))
        if not skip:
            todo.append((bug, c))
    with (out / "candidates.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "date", "author", "subject", "skip"])
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} commit fix, chạy {len(todo)}", flush=True)

    for i, (bug, c) in enumerate(todo, 1):
        d = out / bug.id
        if (d / "verify.json").exists():
            continue
        d.mkdir(exist_ok=True)
        (d / "bug.json").write_text(json.dumps(bug.__dict__, ensure_ascii=False, indent=2), encoding="utf-8")
        try:
            r = verify(cfg, bug, commit_diff(cfg.repo, c.sha))
        except Exception as e:                                       # 1 commit lỗi không dừng cả lượt replay
            log.exception("%s lỗi", bug.id)
            (d / "error.txt").write_text(repr(e), encoding="utf-8")
            print(f"[{i}/{len(todo)}] {bug.id}: EXCEPTION {e!r}", flush=True)
            continue
        r.save(d / "verify.json")
        (d / "verify.md").write_text(verify_markdown(r, c.subject), encoding="utf-8")
        print(f"[{i}/{len(todo)}] {bug.id}: {verdict(r)} tokens={r.patch.tokens} seconds={r.seconds} | {c.subject[:70]}",
              flush=True)
    print(summarize(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
