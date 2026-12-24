"""Commit `fix...` → BugSpec để chế độ verify kiểm chứng: B = commit cha, G = commit, issue_text = message.
Lọc trước khi tốn token: tiêu đề quá chung chung, không đụng file .py, diff quá lớn."""
from __future__ import annotations
import hashlib, re, subprocess
from dataclasses import dataclass
from pathlib import Path
from ..schema import BugSpec

FIX_RE = re.compile(r"^fix\b", re.I)                                 # fix: / fix(scope): / fix bug ...
PREFIX_RE = re.compile(r"^fix(\([^)]*\))?\s*:?\s*", re.I)
VAGUE = {"bug", "bugs", "minor", "minor bug", "small bug", "bug in", "error", "errors", "issue", "issues",
         "lint", "typo", "conflict", "conflicts", "merge conflict", "test", "tests", "ci", "build"}
MIN_WORDS = 4                                                       # số từ tối thiểu sau prefix
# không phải lỗi hành vi viết pytest được (như EXCLUDE_RE của scripts/mine_bugs.py)
NOT_BEHAVIOR = re.compile(r"\b(vul\w*|cve\w*|deps?|dependenc\w*|requirements?|bump|upgrade|revert|"
                          r"merge\s+(conflicts?|branch\w*)|conflicts?|dropped in merge|"   # "merge contract" là nghiệp vụ
                          r"lint|format(ting)?|typo|langfuse|dockerfile|docker|ci|"
                          r"renam\w*|refactor\w*)\b", re.I)     # rename: test chỉ mô tả lại diff → evidence ảo


def _git(repo: str | Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True,
                          text=True, encoding="utf-8", errors="replace").stdout


@dataclass
class FixCommit:
    sha: str
    subject: str
    body: str = ""
    date: str = ""
    author: str = ""

    @property
    def message(self) -> str:
        return (self.subject + "\n\n" + self.body).strip()


def fix_commits(repo: str | Path, rev_range: str, since: str = "", until: str = "") -> list[FixCommit]:
    """Commit không phải merge có tiêu đề bắt đầu bằng `fix`, cũ trước mới sau. `rev_range`: vd `base..head`, `src/dev`."""
    args = ["log", "--no-merges", "--reverse", "--format=%H%x1f%ad%x1f%an%x1f%s%x1f%b%x1e", "--date=short"]
    args += [f"--since={since}"] if since else []
    args += [f"--until={until}"] if until else []
    out = []
    for rec in _git(repo, *args, rev_range).split("\x1e"):
        if not rec.strip():
            continue
        sha, date, author, subject, body = rec.strip("\n").split("\x1f")
        if FIX_RE.match(subject):
            out.append(FixCommit(sha=sha, subject=subject.strip(), body=body.strip(), date=date, author=author))
    return out


def vague_reason(c: FixCommit) -> str:
    """"" nếu message đủ để validator hiểu bug; ngược lại lý do bỏ qua."""
    rest = PREFIX_RE.sub("", c.subject).strip().lower()
    words = re.findall(r"\w+", rest)
    if rest in VAGUE or rest.rstrip(".") in VAGUE:
        return f"tiêu đề chung chung: {c.subject!r}"
    if len(words) < MIN_WORDS and len(re.findall(r"\w+", c.body)) < MIN_WORDS:
        return f"mô tả quá ngắn (< {MIN_WORDS} từ): {c.subject!r}"
    m = NOT_BEHAVIOR.search(rest)
    if m:
        return f"không phải lỗi hành vi ({m[0]}): {c.subject!r}"
    return ""


def _is_test(path: str) -> bool:
    name = Path(path).name
    return name.startswith("test_") or name.endswith("_test.py") or "/tests/" in f"/{path}" or name == "conftest.py"


def py_changes(repo: str | Path, sha: str) -> tuple[list[str], int]:
    """File .py (không phải test) commit sửa/thêm và tổng số dòng +/- trên các file đó."""
    files, lines = [], 0
    for row in _git(repo, "show", "--numstat", "--format=", sha).splitlines():
        add, dele, path = row.split("\t", 2)
        if path.endswith(".py") and not _is_test(path) and add != "-":
            files.append(path)
            lines += int(add) + int(dele)
    return files, lines


def commit_diff(repo: str | Path, sha: str) -> str:
    return _git(repo, "diff", "--binary", f"{sha}^", sha)


def patch_key(repo: str | Path, c: FixCommit) -> str:
    """Khoá chống chạy trùng: patch-id (giữ nguyên khi rebase) + hash message (đổi khi dev amend message)."""
    pid = subprocess.run(["git", "-C", str(repo), "patch-id", "--stable"], input=_git(repo, "show", c.sha),
                         capture_output=True, text=True, encoding="utf-8").stdout.split()
    return f"{pid[0] if pid else c.sha}-{hashlib.sha1(c.message.encode()).hexdigest()[:10]}"


def commit_bug(repo: str | Path, c: FixCommit, repo_name: str, max_lines: int = 0,
               prefix: str = "fix") -> tuple[BugSpec | None, str]:
    """(BugSpec, "") hoặc (None, lý do bỏ qua). BugSpec.test_g không dùng: commit thật không có test ẩn."""
    reason = vague_reason(c)
    if reason:
        return None, reason
    files, lines = py_changes(repo, c.sha)
    if not files:
        return None, "không sửa file .py (prompt/config) → không viết pytest repro được"
    if max_lines and lines > max_lines:
        return None, f"diff .py quá lớn ({lines} dòng > {max_lines})"
    parent = _git(repo, "rev-parse", f"{c.sha}^").strip()
    return BugSpec(id=f"{prefix}_{c.sha[:8]}", repo=repo_name, B=parent, G=c.sha, files=files,
                   issue_text=c.message, test_g=""), ""
