"""Chế độ vá bug từ GitLab Issue: issue có chữ `fixassist` trong tiêu đề (vd "[fixassist] ...") → engine agentic (fixer + validator, Cổng 1/2) →
có bằng chứng: nhánh fixassist/issue-<iid> (bản vá + test repro) + Draft MR "Closes #iid" → mail cho người tạo issue.
Không đủ bằng chứng: không tạo MR, mail giải thích vì sao + cần bổ sung gì. Không bao giờ merge.

  python -m fixassist.ci.intake --config configs/lds_fix.yaml --gitlab-url https://gitlab.example.com \\
      --project grp/app --target dev --issue 12 --dry-run      # 1 issue: chạy engine, không push/MR/mail
  python -m fixassist.ci.intake ... --issue 12                   # 1 issue: push nhánh + Draft MR + mail
  python -m fixassist.ci.intake ...                              # mọi issue mở có "fixassist" trong tiêu đề
Chạy lại an toàn: issue đã xử lý với cùng nội dung thì bỏ qua (state.json); sửa mô tả → chạy lại, cập nhật MR cũ.
"""
from __future__ import annotations
import argparse, fcntl, hashlib, json, logging, re, subprocess, sys, time
from dataclasses import dataclass, replace
from functools import partial
from pathlib import Path
from ..config import Config
from ..gate1_bsg import Worktree
from ..schema import BugResult, BugSpec
from ..validate.fixed import best_repro
from . import mail
from .explain import describe
from .gate_mr import analyze
from .gitlab import GitLabClient
from .sandbox import ensure_sandbox
from .shadow import BOT_BRANCH_PREFIX, State, _git, _now, git_auth_env, notify, people_emails
from .verify import shrink_diff, verdict, verify_markdown

log = logging.getLogger(__name__)
BRANCH = BOT_BRANCH_PREFIX + "issue-{iid}"
TEST_PATH = "tests/fixassist/test_issue_{iid}.py"
PY_PATH = re.compile(r"[\w./-]+\.py\b")
MARK = "fixassist"                                                  # chữ đánh dấu trong tiêu đề issue
COMMITTER = ("-c", "user.name=FixAssist", "-c", "user.email=fixassist@noreply.local")


@dataclass
class Outcome:
    result: BugResult
    verdict: str
    files: list[str]
    branch: str = ""
    mr: dict | None = None
    test_in_repo: bool = False


def mark_re(mark: str = MARK) -> re.Pattern:
    """"[fixassist]", "(fixassist)", "fixassist:" ... ở bất kỳ đâu trong tiêu đề, không phân biệt hoa thường."""
    return re.compile(rf"[\[(]?\b{re.escape(mark)}\b[\])]?\s*:?\s*", re.I)


def has_mark(title: str, mark: str = MARK) -> bool:
    return bool(mark_re(mark).search(title or ""))


def clean_title(title: str, mark: str = MARK) -> str:
    """Bỏ chữ đánh dấu khỏi tiêu đề (dùng cho mô tả lỗi, tiêu đề MR/commit/mail)."""
    return mark_re(mark).sub(" ", title or "").strip(" -–:")


def issue_text(issue: dict) -> str:
    return f"{issue.get('title', '')}\n\n{issue.get('description') or ''}".strip()


def guess_files(repo: str, base: str, text: str) -> list[str]:
    """Đường dẫn .py nhắc trong mô tả/log mà có thật tại `base`; rỗng → fixer tự tìm bằng grep/find_callers."""
    out = []
    for p in dict.fromkeys(m.lstrip("./") for m in PY_PATH.findall(text)):
        if subprocess.run(["git", "-C", repo, "cat-file", "-e", f"{base}:{p}"], capture_output=True).returncode == 0:
            out.append(p)
    return out


def changed_files(diff: str) -> list[str]:
    return list(dict.fromkeys(m[1] for m in re.finditer(r"^\+\+\+ b/(\S+)", diff, re.M)))


def run_fix(cfg: Config, bug: BugSpec, attempts: int, explainer=None, **kw) -> BugResult:
    """Engine agentic như run.py nhưng không có test ẩn: kết quả chỉ dựa trên Cổng 1/2. `kw` → run_agentic (test)."""
    from ..agentic.graph import run_agentic                         # cần `pip install -e ".[agentic]"`
    t0 = time.time()
    with Worktree(cfg.repo, bug.B) as wt:
        s = run_agentic(replace(cfg, max_attempts=attempts), bug, wt, gated=True, **kw)
    checks = s.get("checks", [])
    repro = best_repro(checks)
    patch = s["patch"]
    g2 = analyze(cfg.repo, bug.B, patch.diff, cfg.scope_dirs).result if s.get("gate1") else None
    r = BugResult(bug_id=bug.id, mode="gate" if attempts == 1 else "gate+feedback", seed=0,
                  patch=replace(patch, test_code=repro.code if repro else ""), gate1=s.get("gate1"), gate2=g2,
                  fixed=None, proposed=bool(s.get("proposed")), checks=checks, engine="intake")
    r.explanation, tokens = (explainer or partial(describe, change="bản vá"))(cfg, r, verdict(r), bug.issue_text,
                                                                             shrink_diff(patch.diff))
    r.patch = replace(r.patch, tokens=r.patch.tokens + tokens)
    r.seconds = round(time.time() - t0, 1)
    return r


def push_branch(cfg: Config, bug: BugSpec, r: BugResult, issue: dict) -> tuple[str, bool]:
    """Commit bản vá (+ test repro) lên B trong worktree tạm, push vào nhánh của bot (ghi đè được khi chạy lại).
    → (nhánh, test có được commit không). Repo bỏ qua thư mục test (.gitignore) → không ép thêm, test nằm trong mô tả MR."""
    test_in_repo = False
    iid, branch = issue["iid"], BRANCH.format(iid=issue["iid"])
    with Worktree(cfg.repo, bug.B) as wt:
        a = subprocess.run(["git", "-C", str(wt), "apply", "--index", "--whitespace=nowarn", "-"],
                           input=r.patch.diff.encode("utf-8"), capture_output=True)
        if a.returncode != 0:
            raise RuntimeError(f"không áp được bản vá: {a.stderr.decode(errors='replace')[-300:]}")
        rel = TEST_PATH.format(iid=iid)
        ignored = subprocess.run(["git", "-C", str(wt), "check-ignore", "-q", rel]).returncode == 0
        if r.patch.test_code and not ignored:
            test = wt / rel
            test.parent.mkdir(parents=True, exist_ok=True)
            test.write_text(r.patch.test_code, encoding="utf-8")
            _git(str(wt), "add", rel)
            test_in_repo = True
        msg = f"fix: {issue.get('title', '')}\n\nTạo tự động bởi FixAssist từ issue #{iid}.\n\nCloses #{iid}"
        _git(str(wt), *COMMITTER, "commit", "-q", "-m", msg)
        _git(str(wt), "push", "-q", "origin", f"+HEAD:refs/heads/{branch}", env=git_auth_env())
    return branch, test_in_repo


def mr_description(issue: dict, r: BugResult, files: list[str], test_in_repo: bool) -> str:
    path = TEST_PATH.format(iid=issue["iid"])
    test = (f"\n- Test tái hiện lỗi: `{path}`" if test_in_repo else
            "\n- Test tái hiện lỗi: xem mục \"Test repro do bot viết\" bên dưới (repo bỏ qua thư mục test trong "
            ".gitignore nên không commit)") if r.patch.test_code else ""
    return (f"Bản vá tạo tự động bởi FixAssist từ issue #{issue['iid']}.\n\n"
            f"- File sửa: {', '.join(f'`{f}`' for f in files)}{test}\n\n"
            f"{verify_markdown(r, issue.get('title', ''))}\n\n"
            f"> Gợi ý tự động – người review quyết định. Không auto-merge.\n\nCloses #{issue['iid']}\n")


def open_mr(client, project: str, branch: str, target: str, issue: dict, desc: str) -> dict:
    """MR đang mở từ nhánh này (chạy lại issue) → cập nhật mô tả; chưa có → tạo Draft MR."""
    old = client.find_mr(project, branch)
    if old:
        return client.update_mr(project, old["iid"], desc)
    return client.create_mr(project, branch, target, f"Draft: fix: {issue.get('title', '')}", desc)


def process_issue(cfg: Config, client, project: str, issue: dict, target: str, st: State, out: Path,
                  dry_run: bool, attempts: int, send: bool = True, **kw) -> Outcome | None:
    issue = {**issue, "title": clean_title(issue.get("title", ""))}
    iid, text = issue["iid"], issue_text(issue)
    key = hashlib.sha1(text.encode()).hexdigest()[:12]
    if st.done.get(str(iid), {}).get("key") == key:
        return None                                                 # cùng nội dung đã xử lý
    _git(cfg.repo, "fetch", "-q", "--no-tags", "origin", f"+refs/heads/{target}:refs/remotes/origin/{target}",
         env=git_auth_env())
    base = _git(cfg.repo, "rev-parse", f"refs/remotes/origin/{target}")
    bug = BugSpec(id=f"issue_{iid}", repo=Path(cfg.repo).name, B=base, G=base,
                  files=guess_files(cfg.repo, base, text), issue_text=text, test_g="")
    r = run_fix(cfg, bug, attempts, **kw)
    o = Outcome(result=r, verdict=verdict(r), files=changed_files(r.patch.diff))
    d = out / "issues" / bug.id
    d.mkdir(parents=True, exist_ok=True)
    r.save(d / "result.json")
    (d / "patch.diff").write_text(r.patch.diff, encoding="utf-8")
    if r.proposed and not dry_run:
        o.branch, o.test_in_repo = push_branch(cfg, bug, r, issue)
        o.mr = open_mr(client, project, o.branch, target, issue, mr_description(issue, r, o.files, o.test_in_repo))
    body, html = mail.build_fix(issue, o.mr, o.branch, r, o.verdict, o.files, r.gate2)
    (d / "mail.md").write_text(body, encoding="utf-8")
    if send and not dry_run:
        notify(body, to=people_emails([issue.get("author") or {}]), html=html)
    if not dry_run:                                                 # dry-run không đánh dấu: chạy thật vẫn xử lý
        st.done[str(iid)] = {"key": key, "verdict": o.verdict, "mr": (o.mr or {}).get("web_url", ""), "at": _now()}
    return o


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Vá bug từ GitLab Issue → Draft MR có bằng chứng + mail (không merge).")
    p.add_argument("--config", required=True)
    p.add_argument("--gitlab-url", required=True)
    p.add_argument("--project", required=True)
    p.add_argument("--target", default="dev", help="nhánh đích của MR (code tại HEAD nhánh này = code lỗi)")
    p.add_argument("--mark", default=MARK, help='chỉ xử lý issue mở có chữ này trong tiêu đề (vd "[fixassist] ...")')
    p.add_argument("--issue", type=int, help="chỉ xử lý 1 issue (bỏ qua điều kiện tiêu đề)")
    p.add_argument("--dry-run", action="store_true", help="chạy engine, ghi kết quả + mail ra file; không push/MR/mail")
    p.add_argument("--feedback", action="store_true", help="vòng phản hồi tối đa cfg.max_attempts lần (mặc định 1)")
    p.add_argument("--repo", default="", help="ghi đè cfg.repo")
    p.add_argument("--out", default="", help="ghi đè cfg.results_dir")
    p.add_argument("-v", "--verbose", action="count", default=0)
    a = p.parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if a.verbose > 1 else logging.INFO if a.verbose else logging.WARNING,
                        format="%(asctime)s %(name)s: %(message)s", datefmt="%H:%M:%S")
    for n in ("httpx", "httpcore", "openai", "anthropic", "langsmith"):
        logging.getLogger(n).setLevel(logging.WARNING)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    cfg = Config.load(a.config)
    cfg = replace(cfg, repo=a.repo or cfg.repo, results_dir=a.out or cfg.results_dir)
    ensure_sandbox(cfg.repo)
    out = Path(cfg.results_dir)
    out.mkdir(parents=True, exist_ok=True)
    lock = (out / ".lock").open("w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("lượt trước vẫn đang chạy, bỏ qua", file=sys.stderr)
        return 0
    client = GitLabClient(a.gitlab_url)
    st = State(out / "state.json")
    issues = [client.get_issue(a.project, a.issue)] if a.issue else \
        [i for i in client.list_issues(a.project, a.mark) if has_mark(i.get("title", ""), a.mark)]
    attempts = cfg.max_attempts if a.feedback else 1
    for issue in sorted(issues, key=lambda i: i["iid"]):
        try:
            o = process_issue(cfg, client, a.project, issue, a.target, st, out, a.dry_run, attempts)
        except Exception as e:                                       # 1 issue lỗi không chặn issue khác
            log.exception("issue #%s lỗi", issue["iid"])
            print(f"issue #{issue['iid']}: lỗi {e!r}", file=sys.stderr)
            continue
        finally:
            st.save()
        if o:
            mr = (o.mr or {}).get("web_url", "(không tạo MR)" if not a.dry_run else "(dry-run)")
            mail_path = out / "issues" / o.result.bug_id / "mail.md"
            print(f"issue #{issue['iid']}: {o.verdict} · {o.result.patch.tokens:,} tokens · {o.result.seconds}s · {mr}")
            print(f"  mail: {mail_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
