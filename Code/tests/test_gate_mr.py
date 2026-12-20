import subprocess
from pathlib import Path
import pytest
from fixassist.ci import gate_mr
from fixassist.ci.gitlab import GitLabClient, MockGitLabClient, changes_to_diff

MONEY_B = "def parse_money(s):\n    return int(s)\n"
MONEY_G = "def parse_money(s, sep):\n    return int(s.replace(sep, ''))\n"
USE = "from money import parse_money\n\nprint(parse_money('1'))\n"


def git(repo: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True, text=True).stdout.strip()


@pytest.fixture
def repo(tmp_path: Path):
    r = tmp_path / "repo"
    r.mkdir()
    git(r, "init", "-q")
    git(r, "config", "user.email", "t@t"); git(r, "config", "user.name", "t")
    git(r, "config", "core.autocrlf", "true")       # tái hiện checkout CRLF trên Windows
    (r / "money.py").write_text(MONEY_B); (r / "use.py").write_text(USE)
    git(r, "add", "-A"); git(r, "commit", "-qm", "base")
    B = git(r, "rev-parse", "HEAD")
    (r / "money.py").write_text(MONEY_G); (r / "README.md").write_text("doc\n")
    git(r, "add", "-A"); git(r, "commit", "-qm", "head")
    return r, B, git(r, "rev-parse", "HEAD")


# ---- mock client (DoD)

def test_mock_client_post_note_writes_file(tmp_path: Path):
    c = MockGitLabClient(tmp_path / "notes", mrs={7: {"changes": [], "diff_refs": {"base_sha": "abc"}}})
    assert c.get_mr_diff("grp/app", 7)["diff_refs"]["base_sha"] == "abc"
    n1 = c.post_note("grp/app", 7, "### báo cáo 1")
    n2 = c.post_note("grp/app", 7, "### báo cáo 2")
    assert Path(n1["path"]).read_text(encoding="utf-8") == "### báo cáo 1"
    assert Path(n2["path"]).name == "grp_app_mr7_note2.md"
    assert [n["id"] for n in c.notes] == [1, 2]
    with pytest.raises(KeyError):
        c.get_mr_diff("grp/app", 8)


def test_mock_client_has_no_merge():
    assert not any("merge" in m or "approve" in m for m in dir(MockGitLabClient) + dir(GitLabClient)
                   if not m.startswith("_"))


def test_real_client_requires_token_and_builds_url(monkeypatch):
    monkeypatch.delenv("GITLAB_TOKEN", raising=False)
    with pytest.raises(RuntimeError, match="GITLAB_TOKEN"):
        GitLabClient("https://gitlab.example.com")
    monkeypatch.setenv("GITLAB_TOKEN", "x")
    c = GitLabClient("https://gitlab.example.com/")
    assert c._url("grp/app", 12, "notes") == \
        "https://gitlab.example.com/api/v4/projects/grp%2Fapp/merge_requests/12/notes"


# ---- phân tích diff

def test_base_head_report(repo):
    r, B, G = repo
    a = gate_mr.analyze(r, B, gate_mr.diff_between(r, B, G))
    assert a.result.label == "HIGH"
    assert a.files == ["money.py"] and a.skipped == ["README.md"]
    md = gate_mr.render(a, "B..G")
    assert "🔴 HIGH" in md and "`parse_money`" in md and "Không auto-merge" in md


def test_diff_file_matches_base_head(repo, tmp_path: Path):
    r, B, G = repo
    d = tmp_path / "mr.diff"
    d.write_text(git(r, "diff", B, G) + "\n")
    a = gate_mr.analyze(r, B, d.read_text())
    assert a.result.label == "HIGH"


def test_gitlab_changes_roundtrip(repo):
    r, B, _ = repo
    body = "@@ -1,2 +1,2 @@\n-def parse_money(s):\n-    return int(s)\n+def parse_money(s, sep):\n+    return int(s.replace(sep, ''))\n"
    diff = changes_to_diff([{"old_path": "money.py", "new_path": "money.py", "diff": body}])
    assert gate_mr.analyze(r, B, diff).result.label == "HIGH"


def test_bad_diff_is_inconclusive(repo):
    r, B, _ = repo
    a = gate_mr.analyze(r, B, "diff --git a/x.py b/x.py\n--- a/x.py\n+++ b/x.py\n@@ -1 +1 @@\n-a\n+b\n")
    assert a.result is None
    assert "INCONCLUSIVE" in gate_mr.render(a, "bad")


def test_cli_post_with_mock(repo, tmp_path: Path, capsys):
    r, B, G = repo
    rc = gate_mr.main(["--repo", str(r), "--base", B, "--head", G, "--post", "--project", "grp/app",
                       "--mr", "3", "--mock-dir", str(tmp_path / "notes"), "--no-llm"])   # test rule-only, không gọi LLM
    assert rc == 0
    out = capsys.readouterr().out
    assert "HIGH" in out
    assert (tmp_path / "notes" / "grp_app_mr3_note1.md").read_text(encoding="utf-8").strip() == out.strip()
