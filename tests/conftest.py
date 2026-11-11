import subprocess
import pytest
from fixassist.schema import BugSpec

BUGGY = '''def parse_money(s: str) -> int:
    s = s.strip()
    return int(float(s))


def fmt(n: int) -> str:
    return f"{n:,}"
'''
CALLER = "from m.calc import parse_money\n\n\ndef total(xs):\n    return sum(parse_money(x) for x in xs)\n"


class ToyRepo:
    """Repo git tạm: m/calc.py có bug parse_money('1.234.567') (dấu chấm hàng nghìn)."""

    def __init__(self, path):
        self.path = path
        self.git("init", "-q")
        self.git("config", "user.email", "t@t")
        self.git("config", "user.name", "t")
        for f, src in {"m/__init__.py": "", "m/calc.py": BUGGY, "m/use.py": CALLER, "conftest.py": ""}.items():
            (path / f).parent.mkdir(parents=True, exist_ok=True)
            (path / f).write_bytes(src.encode())
        self.git("add", "-A")
        self.git("commit", "-qm", "buggy")
        self.B = self.git("rev-parse", "HEAD").strip()

    def bug(self) -> BugSpec:
        return BugSpec(id="t1", repo="toy", B=self.B, G=self.B, files=["m/calc.py"], issue_text="'1.234.567' đọc sai")

    def git(self, *a) -> str:
        return subprocess.run(["git", "-C", str(self.path), *a], check=True, capture_output=True).stdout.decode()

    def diff(self, old: str, new: str, f: str = "m/calc.py") -> str:
        """Diff thay `old` bằng `new` trong file `f` (không đổi repo)."""
        p = self.path / f
        src = p.read_bytes()
        p.write_bytes(src.decode().replace(old, new).encode())
        d = self.git("diff")
        p.write_bytes(src)
        return d


@pytest.fixture
def toy(tmp_path):
    return ToyRepo(tmp_path)
