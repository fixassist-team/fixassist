"""Hợp đồng dữ liệu chung giữa các module. ĐỔI FILE NÀY PHẢI QUA LEADER."""
from __future__ import annotations
import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Literal

EvidenceRole = Literal["bug_discriminating", "regression_only", "misleading", "failing", "error"]
RiskLabel = Literal["LOW", "REVIEW", "HIGH", "INCONCLUSIVE"]


@dataclass
class BugSpec:
    id: str
    repo: str
    B: str                      # commit lỗi
    G: str                      # commit sửa (gold) — agent KHÔNG được thấy
    files: list[str]
    issue_text: str             # mô tả triệu chứng, không lộ cách sửa
    test_g: str = "test_g.py"   # test ẩn, nằm cạnh bug.json

    @classmethod
    def load(cls, bug_dir: str | Path) -> "BugSpec":
        d = json.loads((Path(bug_dir) / "bug.json").read_text())
        return cls(**d)


@dataclass
class Patch:
    bug_id: str
    diff: str                   # unified diff, áp bằng `git apply`
    test_code: str              # test tái hiện do agent viết
    rationale: str = ""
    attempt: int = 1
    tokens: int = 0


@dataclass
class TestRun:
    state: Literal["B", "S", "G"]
    passed: bool
    returncode: int
    seconds: float
    log_tail: str = ""


@dataclass
class Gate1Result:
    runs: list[TestRun]
    role: EvidenceRole
    ok: bool                    # True nếu FAIL@B & PASS@S
    feedback: str = ""          # trả lại agent khi không ok
    attempts: int = 1           # số lần chạy B/S/G (>1 nghĩa là đã retry do flaky/timeout)


@dataclass
class ImpactItem:
    symbol: str
    change: str                 # vd "signature: (a, b) -> (a, b, c)", "removed"
    callers: list[str] = field(default_factory=list)


@dataclass
class Gate2Result:
    label: RiskLabel
    items: list[ImpactItem]
    reasons: list[str]


@dataclass
class BugResult:
    bug_id: str
    mode: str
    seed: int
    patch: Patch | None
    gate1: Gate1Result | None
    gate2: Gate2Result | None
    fixed: bool | None          # test_g PASS@S (chấm ẩn)
    proposed: bool              # có được đề xuất lên MR không
    seconds: float = 0.0

    def save(self, path: str | Path) -> None:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(json.dumps(asdict(self), ensure_ascii=False, indent=2))
