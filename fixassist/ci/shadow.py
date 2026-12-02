"""Bước 1: chạy ngầm trên MR thật. Mỗi lần gọi (cron) = 1 lượt quét; KHÔNG post gì lên GitLab, chỉ đọc API.

  python -m fixassist.ci.shadow --config configs/app_shadow.yaml --gitlab-url https://gitlab.example.com \
      --project trueid-ocr/ocr/demo-service --target dev

Mỗi MR mới / có push mới:
  - Cổng 2 trên diff MR (1 lần mỗi head SHA)
  - verify từng commit `fix` chưa xử lý (khoá = patch-id + hash message: rebase không chạy lại, amend message thì có)
Kết quả: <out>/reports/mr<iid>_<head8>.md, một dòng trong <out>/digest.md, và POST {"text": ...} tới
FIXASSIST_NOTIFY_WEBHOOK nếu đặt. Token GitLab trong env GITLAB_TOKEN; git fetch nhận token qua env, không qua argv/URL.
"""
from __future__ import annotations
import argparse, base64, fcntl, json, logging, os, subprocess, sys, urllib.request
from collections import Counter
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from ..config import Config
from ..schema import Gate2Result
from . import mail
from .commits import commit_bug, commit_diff, fix_commits, patch_key
from .gate_mr import analyze, diff_between, render
from .gitlab import GitLabClient
from .sandbox import ensure_sandbox
from .verify import verdict, verify, verify_markdown

log = logging.getLogger(__name__)
BOT_BRANCH_PREFIX = "fixassist/"                    # nhánh do ci/intake.py tạo; shadow bỏ qua MR từ các nhánh này


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _git(repo: str, *args: str, env: dict | None = None) -> str:
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, env=env)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args[:2])}: {r.stderr.strip()[-300:]}")
    return r.stdout.strip()


def git_auth_env(token_env: str = "GITLAB_TOKEN") -> dict:
    """Env cho git fetch/push tới GitLab: Basic auth oauth2:<token> qua env, không lộ trong `ps` hay URL remote."""
    env = dict(os.environ)
    token = os.environ.get(token_env, "")
    if token:
        auth = base64.b64encode(f"oauth2:{token}".encode()).decode()
        env.update(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="http.extraHeader",
                   GIT_CONFIG_VALUE_0=f"Authorization: Basic {auth}")
    return env


def fetch_mr(repo: str, iid: int, target: str, token_env: str = "GITLAB_TOKEN", head_sha: str = "") -> tuple[str, str]:
    """Fetch nhánh đích + refs/merge-requests/<iid>/head vào clone sandbox → (base, head).
    MR cũ có thể đã mất ref đó: nếu biết `head_sha` (MR đã merge → nằm trong nhánh đích) thì chỉ fetch nhánh đích."""
    env = git_auth_env(token_env)
    branch = f"+refs/heads/{target}:refs/remotes/origin/{target}"
    try:
        _git(repo, "fetch", "-q", "--no-tags", "origin", branch, f"+refs/merge-requests/{iid}/head:refs/fa/mr/{iid}", env=env)
        head = _git(repo, "rev-parse", f"refs/fa/mr/{iid}")
    except RuntimeError as e:
        if not head_sha or "couldn't find remote ref" not in str(e):
            raise
        _git(repo, "fetch", "-q", "--no-tags", "origin", branch, env=env)
        head = _git(repo, "rev-parse", "--verify", f"{head_sha}^{{commit}}")
    return _git(repo, "merge-base", f"refs/remotes/origin/{target}", head), head


def people_emails(users: list[dict]) -> list[str]:
    """Email của các user GitLab. GitLab không trả email (public_email thường trống) và email commit hay sai
    (git config chưa đặt) → <username>@FIXASSIST_EMAIL_DOMAIN, ngoại lệ qua FIXASSIST_EMAIL_MAP
    ("user1=a@x.com,user2=b@y.com"). Không đặt domain → [] (chỉ gửi FIXASSIST_NOTIFY_TO)."""
    domain = os.environ.get("FIXASSIST_EMAIL_DOMAIN", "").strip().lstrip("@")
    if not domain:
        return []
    overrides = dict(p.strip().split("=", 1) for p in os.environ.get("FIXASSIST_EMAIL_MAP", "").split(",") if "=" in p)
    out: list[str] = []
    for u in users:
        name = (u or {}).get("username")
        email = overrides.get(name, f"{name}@{domain}").strip() if name else ""
        if email and email not in out:
            out.append(email)
    return out


def mr_people_emails(mr: dict) -> list[str]:
    """Người tạo + reviewer của MR."""
    return people_emails([mr.get("author") or {}, *(mr.get("reviewers") or [])])


def notify_payload(text: str, to: list[str] = (), html: str = "") -> dict:
    """{"text"} cho Slack/Google Chat/Mattermost. Webhook chuyển mail (Apps Script/Power Automate): thêm `to`
    (FIXASSIST_NOTIFY_TO + `to` của từng MR, cách nhau dấu phẩy) và `secret` (FIXASSIST_NOTIFY_SECRET) để phía nhận
    kiểm tra. Chỉ thêm khi có giá trị: Google Chat từ chối trường lạ."""
    payload = {"text": text}
    rcpt = [a.strip() for a in os.environ.get("FIXASSIST_NOTIFY_TO", "").split(",") if a.strip()]
    rcpt += [a for a in to if a not in rcpt]
    if rcpt:
        payload["to"] = ",".join(rcpt)
    if os.environ.get("FIXASSIST_NOTIFY_SECRET"):
        payload["secret"] = os.environ["FIXASSIST_NOTIFY_SECRET"]
    if html and rcpt:                               # html chỉ cho webhook chuyển mail (có người nhận)
        payload["html"] = html
    return payload


def notify(text: str, to: list[str] = (), html: str = "") -> None:
    url = os.environ.get("FIXASSIST_NOTIFY_WEBHOOK", "")
    if not url:
        return
    req = urllib.request.Request(url, data=json.dumps(notify_payload(text, to, html)).encode(), method="POST",
                                 headers={"Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req, timeout=15).close()
    except Exception as e:                          # không có thông báo thì vẫn còn file report
        log.warning("notify lỗi: %r", e)


class State:
    def __init__(self, path: Path):
        self.path = path
        d = json.loads(path.read_text()) if path.exists() else {}
        self.last_poll: str = d.get("last_poll", "")
        self.gate2: dict[str, str] = d.get("gate2", {})            # iid → head SHA đã chạy Cổng 2
        self.done: dict[str, dict] = d.get("done", {})             # patch key → {sha, verdict, report}

    def save(self) -> None:
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"last_poll": self.last_poll, "gate2": self.gate2, "done": self.done}, indent=2))
        tmp.replace(self.path)


def process_mr(cfg: Config, mr: dict, st: State, out: Path, run_verify: bool, send: bool = True) -> str:
    """Trả report markdown ("" nếu không có gì mới). MR có `diff_refs` (MR đã merge, lấy bằng get_mr) → dùng
    base/head lúc merge thay vì merge-base với nhánh đích hiện tại (đã chứa MR → diff rỗng)."""
    iid, target = mr["iid"], mr["target_branch"]
    refs = mr.get("diff_refs") or {}
    base, head = fetch_mr(cfg.repo, iid, target, head_sha=refs.get("head_sha", ""))
    if refs.get("base_sha") and refs.get("head_sha"):
        base, head = refs["base_sha"], refs["head_sha"]
    sections, verdicts, g2 = [], [], None
    items: list[mail.Item] = []
    if st.gate2.get(str(iid)) != head:
        a = analyze(cfg.repo, base, diff_between(cfg.repo, base, head), cfg.scope_dirs)
        g2 = a.result or Gate2Result(label="INCONCLUSIVE", items=[], reasons=[a.error])
        sections.append(render(a, f"Cổng 2 !{iid}"))
        st.gate2[str(iid)] = head
    for c in fix_commits(cfg.repo, f"{base}..{head}"):
        key = patch_key(cfg.repo, c)
        if key in st.done:
            continue
        bug, skip = commit_bug(cfg.repo, c, Path(cfg.repo).name)
        if skip or not run_verify:
            skip = skip or "--no-verify"
            sections.append(f"#### `fix_{c.sha[:8]}` {c.subject}\n- bỏ qua: {skip}")
            st.done[key] = {"sha": c.sha, "verdict": "skipped", "reason": skip}
            items.append(("skipped", c, None, skip))
            continue
        d = out / "verify" / bug.id
        d.mkdir(parents=True, exist_ok=True)
        r = verify(cfg, bug, commit_diff(cfg.repo, c.sha))
        md = verify_markdown(r, c.subject)
        r.save(d / "verify.json")
        (d / "verify.md").write_text(md, encoding="utf-8")
        sections.append(md)
        verdicts.append(verdict(r))
        items.append((verdicts[-1], c, r, ""))
        st.done[key] = {"sha": c.sha, "verdict": verdicts[-1], "report": str(d / "verify.md")}
    if not sections:
        return ""
    head_line = (f"## MR !{iid}: {mr.get('title', '')}\n{mr.get('web_url', '')} · tác giả "
                 f"{(mr.get('author') or {}).get('username', '?')} · `{base[:8]}..{head[:8]}` → `{target}`")
    report = "\n\n".join([head_line, *sections]) + "\n"
    path = out / "reports" / f"mr{iid}_{head[:8]}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(report, encoding="utf-8")
    summary = f"[FixAssist] MR !{iid} {mr.get('title', '')[:80]} – verify: {', '.join(verdicts) or 'không có'} → {path}"
    with (out / "digest.md").open("a", encoding="utf-8") as f:
        f.write(f"- {_now()} {summary}\n")
    if send:
        text, html = mail.build(mr, g2, items, report)
        notify(text, to=mr_people_emails(mr), html=html)
    return report


def history(cfg: Config, a: argparse.Namespace) -> int:
    """Chạy lại luồng shadow trên MR đã merge (cũ trước mới sau), không gửi thông báo. Chạy lại an toàn: state riêng."""
    out = Path(cfg.results_dir)
    out.mkdir(parents=True, exist_ok=True)
    st = State(out / "state.json")
    client = GitLabClient(a.gitlab_url)
    mrs = [m for m in client.list_mrs(a.project, "merged", f"{a.merged_since}T00:00:00Z", a.target)
           if (m.get("merged_at") or "") >= a.merged_since]
    print(f"{len(mrs)} MR đã merge từ {a.merged_since}", flush=True)
    for m in sorted(mrs, key=lambda m: m.get("merged_at") or ""):
        try:
            report = process_mr(cfg, client.get_mr(a.project, m["iid"]), st, out, not a.no_verify, send=False)
        except Exception as e:
            log.exception("MR !%s lỗi", m["iid"])
            print(f"MR !{m['iid']}: lỗi {e!r}", flush=True)
            continue
        finally:
            st.save()
        verdicts = [v["verdict"] for v in st.done.values()]
        print(f"MR !{m['iid']} xong ({'có report' if report else 'không có gì mới'}); "
              f"tổng tới giờ: {dict(Counter(verdicts))}", flush=True)
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Shadow mode: quét MR, chạy Cổng 2 + verify commit fix, không post.")
    p.add_argument("--config", required=True)
    p.add_argument("--gitlab-url", required=True)
    p.add_argument("--project", required=True)
    p.add_argument("--target", default="", help="chỉ MR vào nhánh này (vd dev)")
    p.add_argument("--since-hours", type=float, default=24, help="lần chạy đầu: quét MR cập nhật trong N giờ qua")
    p.add_argument("--no-verify", action="store_true", help="chỉ Cổng 2, không gọi LLM")
    p.add_argument("--merged-since", default="", help="chạy lịch sử: MR đã merge từ ngày này (vd 2026-11-13); "
                   "không gửi thông báo, nên kèm --repo/--out riêng để không đụng lượt shadow đang chạy")
    p.add_argument("--repo", default="", help="ghi đè cfg.repo (clone sandbox khác)")
    p.add_argument("--out", default="", help="ghi đè cfg.results_dir")
    p.add_argument("-v", "--verbose", action="count", default=0)
    a = p.parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if a.verbose > 1 else logging.INFO if a.verbose else logging.WARNING,
                        format="%(asctime)s %(name)s: %(message)s", datefmt="%H:%M:%S")
    for n in ("httpx", "httpcore", "openai", "anthropic", "langsmith"):
        logging.getLogger(n).setLevel(logging.WARNING)
    cfg = Config.load(a.config)
    cfg = replace(cfg, repo=a.repo or cfg.repo, results_dir=a.out or cfg.results_dir)
    ensure_sandbox(cfg.repo)
    if a.merged_since:
        return history(cfg, a)
    out = Path(cfg.results_dir)
    out.mkdir(parents=True, exist_ok=True)
    lock = (out / ".lock").open("w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)            # cron chồng lượt → lượt sau thoát
    except BlockingIOError:
        print("lượt trước vẫn đang chạy, bỏ qua", file=sys.stderr)
        return 0
    st = State(out / "state.json")
    started = _now()
    since = st.last_poll or (datetime.now(timezone.utc) - timedelta(hours=a.since_hours)).isoformat(timespec="seconds")
    mrs = GitLabClient(a.gitlab_url).list_open_mrs(a.project, since)
    failed = False
    for mr in sorted(mrs, key=lambda m: m["iid"]):
        if a.target and mr["target_branch"] != a.target:
            continue
        if str(mr.get("source_branch", "")).startswith(BOT_BRANCH_PREFIX):   # MR do intake tạo: đã có bằng chứng
            continue
        try:
            report = process_mr(cfg, mr, st, out, not a.no_verify)
        except Exception as e:                                       # 1 MR lỗi không chặn MR khác
            log.exception("MR !%s lỗi", mr["iid"])
            print(f"MR !{mr['iid']}: lỗi {e!r}", file=sys.stderr)
            failed = True
            continue
        finally:
            st.save()
        if report:
            print(report)
    if not failed:                                                   # có MR lỗi → lần sau quét lại từ mốc cũ
        st.last_poll = started
    st.save()
    return 0


if __name__ == "__main__":
    sys.exit(main())
