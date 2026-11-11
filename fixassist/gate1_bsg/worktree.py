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
        try:
            subprocess.run(
                ["git", "-C", str(self.repo), "worktree", "add", "-q", "--detach", str(self.path), self.commit],
                check=True, capture_output=True, text=True)
        except BaseException:
            # `git worktree add` lỗi → dọn thư mục tạm ngay, tránh rò rỉ (vì __exit__ sẽ không chạy)
            self._cleanup()
            raise
        return self.path

    def __exit__(self, *exc):
        # Luôn dọn, kể cả khi thân `with` ném exception (__exit__ vẫn được gọi).
        self._cleanup()

    def _cleanup(self) -> None:
        if self.path is None:
            return
        subprocess.run(["git", "-C", str(self.repo), "worktree", "remove", "--force", str(self.path)],
                       check=False, capture_output=True, text=True)
        shutil.rmtree(self.path, ignore_errors=True)
        self.path = None

    @staticmethod
    def apply(path: Path, diff: str) -> bool:
        # input dạng bytes (KHÔNG text=True): text mode trên Windows tự đổi \n → \r\n làm hỏng diff.
        # Áp vào index (blob LF chuẩn) thay vì working tree → không vỡ khi core.autocrlf=true (Windows),
        # rồi checkout-index để working tree phản ánh bản vá cho bước chạy test sau đó. (xem gate_mr.analyze, PR #13)
        r = subprocess.run(["git", "-C", str(path), "apply", "--cached", "--whitespace=nowarn", "-"],
                           input=diff.encode("utf-8"), capture_output=True)
        if r.returncode != 0:
            return False
        r2 = subprocess.run(["git", "-C", str(path), "checkout-index", "-f", "-a"], capture_output=True)
        return r2.returncode == 0
