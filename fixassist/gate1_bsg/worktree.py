from __future__ import annotations
import shutil, subprocess, tempfile
from pathlib import Path


class Worktree:
    """git worktree tạm tại một commit; tự dọn khi thoát."""

    def __init__(self, repo: str | Path, commit: str):
        self.repo, self.commit = Path(repo).resolve(), commit
        self.path: Path | None = None

    def __enter__(self) -> Path:
        self.path = Path(tempfile.mkdtemp(prefix="fa_wt_"))
        subprocess.run(["git", "-C", str(self.repo), "worktree", "add", "-q", "--detach", str(self.path), self.commit],
                       check=True)
        return self.path

    def __exit__(self, *exc):
        subprocess.run(["git", "-C", str(self.repo), "worktree", "remove", "--force", str(self.path)], check=False)
        shutil.rmtree(self.path, ignore_errors=True)

    @staticmethod
    def apply(path: Path, diff: str) -> bool:
        r = subprocess.run(["git", "-C", str(path), "apply", "--whitespace=nowarn", "-"], input=diff, text=True,
                           capture_output=True)
        return r.returncode == 0
