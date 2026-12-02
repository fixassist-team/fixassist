"""Clone sandbox cho bot: mọi worktree/fetch của replay và shadow chỉ chạy trên clone có file đánh dấu.
Repo gốc (vd /data/.../llm-demo-service) chỉ được ĐỌC lúc clone, không bao giờ bị ghi.

  python -m fixassist.ci.sandbox <repo gốc> <thư mục clone mới> [--remote https://gitlab.example.com/grp/app.git]
"""
from __future__ import annotations
import argparse, subprocess, sys
from pathlib import Path

MARKER = "fixassist-sandbox"            # nằm trong .git/ của clone, không bao giờ được commit


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout.strip()


def git_dir(repo: str | Path) -> Path:
    return Path(_git("-C", str(repo), "rev-parse", "--absolute-git-dir"))


def is_sandbox(repo: str | Path) -> bool:
    try:
        return (git_dir(repo) / MARKER).exists()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def ensure_sandbox(repo: str | Path) -> None:
    if not is_sandbox(repo):
        raise SystemExit(f"{repo} không phải clone sandbox (thiếu .git/{MARKER}). "
                         f"Tạo bằng: python -m fixassist.ci.sandbox <repo gốc> <clone mới>")


def make_sandbox(src: str | Path, dst: str | Path, remote: str = "") -> Path:
    """`git init` + `git fetch` từ `src` (chỉ đọc `src`), đặt remote nếu có, ghi file đánh dấu.
    Nhánh local của src → refs/remotes/src-local/*, nhánh remote-tracking (origin/dev...) → refs/remotes/src/*."""
    dst = Path(dst).resolve()
    if dst.exists():
        raise SystemExit(f"{dst} đã tồn tại")
    _git("init", "-q", str(dst))
    _git("-C", str(dst), "fetch", "-q", "--no-tags", str(Path(src).resolve()),
         "+refs/heads/*:refs/remotes/src-local/*", "+refs/remotes/origin/*:refs/remotes/src/*")
    # worktree tạm không tải file LFS (model/tokenizer): giữ pointer, test đơn vị không cần
    for k, v in {"filter.lfs.smudge": "git-lfs smudge --skip -- %f", "filter.lfs.process": "git-lfs filter-process --skip",
                 "filter.lfs.required": "false"}.items():
        _git("-C", str(dst), "config", "--local", k, v)
    if remote:
        _git("-C", str(dst), "remote", "add", "origin", remote)
    (git_dir(dst) / MARKER).write_text(f"cloned from {Path(src).resolve()}\n")
    return dst


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Tạo clone sandbox cho FixAssist (repo gốc chỉ bị đọc).")
    p.add_argument("src")
    p.add_argument("dst")
    p.add_argument("--remote", default="", help="URL remote cho shadow fetch MR; bỏ trống = clone không remote")
    a = p.parse_args(argv)
    print(make_sandbox(a.src, a.dst, a.remote))
    return 0


if __name__ == "__main__":
    sys.exit(main())
