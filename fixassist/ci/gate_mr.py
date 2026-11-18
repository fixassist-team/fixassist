"""Chạy Cổng 2 trên diff của một Merge Request và in báo cáo markdown. COMMENT-ONLY, không bao giờ merge.

  python -m fixassist.ci.gate_mr --repo benchmark_repos/toy-claim --base <B> --head <G>
  python -m fixassist.ci.gate_mr --repo benchmark_repos/toy-claim --base <B> --diff-file some.diff
  python -m fixassist.ci.gate_mr --repo ... --base <B> --head <G> --post --project grp/app --mr 12   # mock
  python -m fixassist.ci.gate_mr --repo ... --project grp/app --mr 12 --gitlab-url https://gitlab... --post
"""
from __future__ import annotations
import argparse, subprocess, sys
from dataclasses import dataclass, field
from pathlib import Path
from ..gate1_bsg.worktree import Worktree
from ..gate2_impact import gate2
from ..schema import Gate2Result
from .gitlab import GitLabClient, MockGitLabClient, changes_to_diff
from .report import gate2_markdown


@dataclass
class MRAnalysis:
    result: Gate2Result | None
    files: list[str] = field(default_factory=list)          # file .py được phân tích
    added: list[str] = field(default_factory=list)          # file .py mới (không có signature cũ)
    skipped: list[str] = field(default_factory=list)        # file không phải Python
    error: str = ""


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8")


def _show(repo: Path, rev: str, path: str) -> str | None:
    r = _git(repo, "show", f"{rev}:{path}")
    return r.stdout if r.returncode == 0 else None


def diff_between(repo: str | Path, base: str, head: str) -> str:
    r = _git(Path(repo), "diff", "--binary", base, head)
    if r.returncode != 0:
        raise RuntimeError(f"git diff {base} {head} lỗi: {r.stderr.strip()}")
    return r.stdout


def analyze(repo: str | Path, base: str, diff: str, scope_dirs: list[str] | None = None,
            gate=gate2) -> MRAnalysis:
    """Áp `diff` lên worktree tại `base`, rồi chạy Cổng 2 với file trước/sau (caller tìm trên code sau patch).
    `gate(repo, before, after, scope_dirs)`: mặc định gate2 rule; truyền bản lai rule+LLM khi gọi từ CLI."""
    repo = Path(repo).resolve()
    if not diff.strip():
        return MRAnalysis(result=gate2(repo, {}, {}), error="")
    with Worktree(repo, base) as wt:
        # áp vào index (blob LF chuẩn) thay vì working tree → không vỡ khi core.autocrlf=true trên Windows
        # input dạng bytes: text mode trên Windows tự đổi \n → \r\n làm hỏng diff
        r = subprocess.run(["git", "-C", str(wt), "apply", "--cached", "--whitespace=nowarn", "-"],
                           input=diff.encode("utf-8"), capture_output=True)
        if r.returncode != 0:
            err = r.stderr.decode("utf-8", errors="replace").strip()
            return MRAnalysis(result=None, error=f"không áp được diff lên {base}: {err}")
        _git(wt, "checkout-index", "-f", "-a")                     # đồng bộ working tree để tìm caller
        st = _git(wt, "diff", "--cached", "--name-status", "-M", "HEAD").stdout.splitlines()
        a = MRAnalysis(result=None)
        before: dict[str, str] = {}
        after: dict[str, str] = {}
        for line in st:
            parts = line.split("\t")
            status, paths = parts[0], parts[1:]
            old, new = paths[0], paths[-1]
            if not (old.endswith(".py") or new.endswith(".py")):
                a.skipped.append(new)
                continue
            if status.startswith("A"):
                a.added.append(new)
                continue
            src = _show(repo, base, old)
            if src is None:
                continue
            a.files.append(old)
            before[old] = src
            if status.startswith("M"):
                after[old] = _show(wt, "", old) or ""                   # `git show :path` = bản trong index
            # D (xoá) / R (đổi tên): không có `after` cho path cũ → gate2 báo "file removed"
        a.result = gate(wt, before, after, scope_dirs)
        return a


def render(a: MRAnalysis, title: str) -> str:
    if a.result is None:
        return f"### FixAssist – {title}\n- **Cổng 2 (ảnh hưởng):** ⚪ INCONCLUSIVE\n  - {a.error}\n" \
               "\n> Gợi ý tự động – người review quyết định. Không auto-merge."
    extra = []
    if a.files:
        extra.append("Đã phân tích: " + ", ".join(f"`{f}`" for f in a.files))
    if a.added:
        extra.append("File Python mới (không có signature cũ để so): " + ", ".join(f"`{f}`" for f in a.added))
    if a.skipped:
        extra.append(f"Bỏ qua {len(a.skipped)} file không phải Python")
    return gate2_markdown(a.result, title, extra)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Cổng 2 trên diff MR → báo cáo markdown (comment-only).")
    p.add_argument("--repo", required=True, help="repo git local chứa code của MR")
    p.add_argument("--base", help="commit gốc của MR (bắt buộc trừ khi lấy từ GitLab)")
    src = p.add_mutually_exclusive_group()
    src.add_argument("--head", help="commit đầu của MR")
    src.add_argument("--diff-file", help="file unified diff (áp lên --base)")
    p.add_argument("--project", help="GitLab project id hoặc 'group/repo'")
    p.add_argument("--mr", type=int, help="MR iid")
    p.add_argument("--gitlab-url", help="vd https://gitlab.example.com; bỏ trống = mock client")
    p.add_argument("--post", action="store_true", help="post báo cáo thành note trên MR (mock: ghi ra file)")
    p.add_argument("--mock-dir", default="results/mr_notes", help="nơi mock client ghi note")
    p.add_argument("--scope-dir", action="append", default=None, help="chỉ tìm caller trong thư mục này (lặp được)")
    p.add_argument("--out", help="ghi báo cáo ra file thay vì chỉ in")
    p.add_argument("--no-llm", action="store_true", help="Chỉ dùng Cổng 2 rule (tắt lớp LLM mặc định)")
    p.add_argument("--config", default="configs/proxy.yaml", help="config chứa mục llm cho lớp LLM")
    p.add_argument("--consult", default="HIGH,REVIEW,INCONCLUSIVE", help="hỏi LLM khi rule ra các nhãn này")
    p.add_argument("--min-conf", type=float, default=0.6, help="ngưỡng confidence để LLM được NÂNG nhãn")
    p.add_argument("--min-conf-down", type=float, default=0.9, help="ngưỡng confidence để LLM được HẠ nhãn HIGH")
    args = p.parse_args(argv)

    if (args.post or (args.gitlab_url and not args.head and not args.diff_file)) and not (args.project and args.mr):
        p.error("--post / lấy diff từ GitLab cần --project và --mr")
    client = GitLabClient(args.gitlab_url) if args.gitlab_url else MockGitLabClient(args.mock_dir)

    base = args.base
    if args.head:
        if not base:
            p.error("--head cần --base")
        diff = diff_between(args.repo, base, args.head)
        title = f"{base[:8]}..{args.head[:8]}"
    elif args.diff_file:
        if not base:
            p.error("--diff-file cần --base")
        diff = Path(args.diff_file).read_text(encoding="utf-8")
        title = Path(args.diff_file).name
    elif args.gitlab_url:
        mr = client.get_mr_diff(args.project, args.mr)
        diff = changes_to_diff(mr.get("changes", []))
        base = base or mr.get("diff_refs", {}).get("base_sha")
        if not base:
            p.error("MR không có diff_refs.base_sha; truyền --base")
        title = f"{args.project}!{args.mr}"
    else:
        p.error("cần --head, --diff-file, hoặc --gitlab-url + --project + --mr")

    gate = gate2                                    # mặc định: Cổng 2 lai rule + LLM (dưới đây)
    if not args.no_llm:
        try:
            from ..config import Config
            from ..gate2_impact.llm_judge import gate2_hybrid, judge_from_config
            judge = judge_from_config(Config.load(args.config))
            consult = tuple(x.strip().upper() for x in args.consult.split(","))

            def gate(repo, before, after, scope):
                return gate2_hybrid(repo, before, after, scope, judge=judge, consult=consult, min_conf=args.min_conf,
                                    min_conf_down=args.min_conf_down)
        except Exception as e:                      # noqa: BLE001 – thiếu langchain/config/key: lùi về rule, không chặn CI
            print(f"[gate_mr] không bật được lớp LLM ({type(e).__name__}: {e}); dùng Cổng 2 rule. "
                  f"Tắt hẳn bằng --no-llm.", file=sys.stderr)
            gate = gate2
    body = render(analyze(args.repo, base, diff, args.scope_dir, gate=gate), title)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(body)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(body, encoding="utf-8")
    if args.post:
        note = client.post_note(args.project, args.mr, body)
        where = note.get("path") or note.get("web_url") or f"note #{note.get('id')}"
        print(f"\n[đã post note → {where}]", file=sys.stderr)
    return 0                       # cổng chỉ tư vấn: không chặn pipeline


if __name__ == "__main__":
    sys.exit(main())
