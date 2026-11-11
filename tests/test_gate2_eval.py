"""Issue #25: bộ đo precision/recall của Cổng 2 (chạy trên repo git nhỏ, không cần mini-claim)."""
import subprocess
from pathlib import Path
import pytest
from fixassist.gate2_impact.evaluate import Case, Row, apply_edits, metrics, run_case, to_markdown

MONEY = "def parse(s):\n    return int(s)\n"
USE = "from money import parse\n\nprint(parse('1'))\n"


def git(repo: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True, text=True).stdout.strip()


@pytest.fixture
def repo(tmp_path: Path):
    r = tmp_path / "repo"
    r.mkdir()
    git(r, "init", "-q"); git(r, "config", "user.email", "t@t"); git(r, "config", "user.name", "t")
    git(r, "config", "core.autocrlf", "true")
    (r / "money.py").write_text(MONEY); (r / "use.py").write_text(USE)
    git(r, "add", "-A"); git(r, "commit", "-qm", "B")
    (r / "money.py").write_text(MONEY.replace("int(s)", "int(s.strip())"))
    git(r, "commit", "-qam", "G")
    return r


def test_commit_case_low(repo):
    row = run_case(repo, Case("x", "gold", "LOW", "", base="HEAD~1", head="HEAD"))
    assert (row.predicted, row.outcome) == ("LOW", "TN")


def test_edit_case_high_with_hint(repo):
    c = Case("x", "tempt", "HIGH", "", base="HEAD", edits=[("money.py", "def parse(s):", "def parse(s, sep):")])
    row = run_case(repo, c)
    assert (row.predicted, row.outcome, row.n_high_callers) == ("HIGH", "TP", 1)
    assert row.hints[0].startswith("use.py:3 `parse('1')` → truyền thêm 'sep'")
    assert git(repo, "status", "--porcelain") == ""          # edit chỉ ghi vào worktree tạm


def test_edit_case_compat_is_review(repo):
    c = Case("x", "compat", "REVIEW", "", base="HEAD", edits=[("money.py", "def parse(s):", "def parse(s, sep='.'):")])
    assert run_case(repo, c).predicted == "REVIEW"


def test_apply_edits_requires_unique_match():
    assert apply_edits("a b", [("a", "c")]) == "c b"
    with pytest.raises(ValueError):
        apply_edits("a a", [("a", "c")])
    with pytest.raises(ValueError):
        apply_edits("b", [("a", "c")])


def _row(expected: str, predicted: str) -> Row:
    return Row(Case("b", "c", expected, "", base="x"), predicted, 0, [], [])


def test_metrics_precision_recall():
    rows = [_row("HIGH", "HIGH"), _row("HIGH", "HIGH"), _row("HIGH", "REVIEW"),   # 2 TP, 1 FN
            _row("LOW", "HIGH"),                                                 # 1 FP
            _row("LOW", "LOW"), _row("REVIEW", "REVIEW")]                        # 2 TN
    m = metrics(rows)
    assert (m["TP"], m["FP"], m["FN"], m["TN"]) == (2, 1, 1, 2)
    assert m["precision"] == pytest.approx(2 / 3) and m["recall"] == pytest.approx(2 / 3)
    assert m["label_accuracy"] == pytest.approx(4 / 6)


def test_metrics_no_positive_predictions():
    m = metrics([_row("HIGH", "LOW"), _row("LOW", "LOW")])
    assert m["precision"] is None and m["recall"] == 0.0


def test_markdown_table():
    md = to_markdown([_row("HIGH", "REVIEW"), _row("LOW", "LOW")])
    assert "| Precision (HIGH) | Recall (HIGH) |" in md
    assert "| 2 | 0 | 0 | 1 | 1 | – | 0.00 |" in md
    assert "FN `b/c`" in md
