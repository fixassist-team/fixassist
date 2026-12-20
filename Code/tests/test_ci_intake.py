"""Chế độ vá bug từ issue: fixer/validator giả, git/pytest/Cổng 1/2 chạy thật, remote = repo toy, GitLab = mock."""
import pytest

pytest.importorskip("langgraph")
from fixassist.ci import intake  # noqa: E402
from fixassist.ci.gitlab import MockGitLabClient  # noqa: E402
from fixassist.ci.sandbox import make_sandbox  # noqa: E402
from fixassist.ci.shadow import State  # noqa: E402
from fixassist.schema import Patch  # noqa: E402
from test_ci_verify import fake_explainer, fake_validator  # noqa: E402
from test_validate import FIX, PRESERVE, REPRO, cfg  # noqa: E402

NOOP = ("return int(float(s))", "return int(float(s.strip()))")
ISSUE = {"iid": 3, "title": "[fixassist] parse_money đọc sai '1.234.567'", "web_url": "mock://issue/3",
         "author": {"username": "cuongpt2"},
         "description": "Trong m/calc.py, parse_money('1.234.567') trả 1 thay vì 1234567 (dấu chấm hàng nghìn)."}


@pytest.fixture
def env(toy, tmp_path_factory, monkeypatch):
    toy.git("branch", "dev", toy.B)
    sb = make_sandbox(toy.path, tmp_path_factory.mktemp("intake") / "sb", remote=str(toy.path))
    c = cfg(toy, 1)
    c.repo, c.results_dir = str(sb), str(sb.parent / "out")
    client = MockGitLabClient(sb.parent / "notes", issues={3: dict(ISSUE)})
    sent = []
    monkeypatch.setattr(intake, "notify", lambda text, to=(), html="": sent.append((text, list(to), html)))
    monkeypatch.setenv("FIXASSIST_EMAIL_DOMAIN", "example.com")
    monkeypatch.delenv("FIXASSIST_NOTIFY_TO", raising=False)
    return toy, c, client, sent, sb.parent


def run(toy, c, client, out, issue, diff_pair, dry_run=False, st=None):
    st = st or State(out / "state.json")

    def fixer(cfg_, b, wd, feedback, attempt=1):
        return Patch(bug_id=b.id, diff=toy.diff(*diff_pair), test_code="", tokens=10)
    return intake.process_issue(c, client, "grp/app", issue, "dev", st, out, dry_run, 1, fixer=fixer,
                                validator=fake_validator([("repro", REPRO), ("preserve", PRESERVE)]),
                                explainer=fake_explainer), st


def test_title_mark():
    assert intake.has_mark("[fixassist] lỗi A") and intake.has_mark("FixAssist: lỗi B") and intake.has_mark("lỗi C (fixassist)")
    assert not intake.has_mark("fixassistant lỗi D") and not intake.has_mark("lỗi E")
    assert intake.clean_title("[fixassist] VehicleReview: mất quan sát") == "VehicleReview: mất quan sát"
    client = MockGitLabClient("x", issues={1: {"iid": 1, "title": "[FixAssist] a"}, 2: {"iid": 2, "title": "b"}})
    assert [i["iid"] for i in client.list_issues("p", "fixassist")] == [1]


def test_guess_files_keeps_existing_paths(toy):
    text = "lỗi ở m/calc.py và ./m/use.py, không phải m/khong_co.py"
    assert intake.guess_files(str(toy.path), toy.B, text) == ["m/calc.py", "m/use.py"]


def test_dry_run_no_push_no_mr_no_mail(env):
    toy, c, client, sent, out = env
    o, st = run(toy, c, client, out, client.issues[3], FIX, dry_run=True)
    assert o.verdict == "evidence" and o.result.proposed and o.mr is None and o.files == ["m/calc.py"]
    assert "fixassist/issue-3" not in toy.git("branch", "--list", "fixassist/*")
    assert not client.mrs and not sent and "3" not in st.done                    # dry-run không đánh dấu
    body = (out / "issues" / "issue_3" / "mail.md").read_text(encoding="utf-8")
    assert body.startswith("Issue #3 · bản vá có bằng chứng (chưa tạo MR)")


def test_evidence_pushes_branch_opens_draft_mr_and_mails_author(env):
    toy, c, client, sent, out = env
    o, st = run(toy, c, client, out, client.issues[3], FIX)
    assert o.branch == "fixassist/issue-3" and o.mr["iid"] == 1
    files = toy.git("show", "--name-only", "--format=%s", "fixassist/issue-3").split()
    assert "m/calc.py" in files and "tests/fixassist/test_issue_3.py" in files
    assert "replace('.', '')" in toy.git("show", "fixassist/issue-3:m/calc.py")
    mr = client.mrs[1]
    assert mr["title"] == "Draft: fix: parse_money đọc sai '1.234.567'"           # đã bỏ chữ đánh dấu
    assert mr["target_branch"] == "dev" and "Closes #3" in mr["description"]
    assert "[fixassist]" not in toy.git("log", "-1", "--format=%s", "fixassist/issue-3")
    text, to, html = sent[0]
    assert to == ["cuongpt2@example.com"] and text.startswith("Issue #3 · đã tạo MR !1 có bằng chứng")
    assert "[!1](mock://mr/1)" in text and "**Đã chứng minh:**" in text and "<blockquote" in html
    assert st.done["3"]["verdict"] == "evidence" and toy.git("status", "--porcelain") == ""

    assert run(toy, c, client, out, client.issues[3], FIX, st=st)[0] is None      # cùng nội dung → bỏ qua
    client.issues[3]["description"] += " Thêm: '12.000' phải ra 12000."
    o2, _ = run(toy, c, client, out, client.issues[3], FIX, st=st)                # sửa mô tả → chạy lại
    assert o2.mr["iid"] == 1 and len(client.mrs) == 1                              # cập nhật MR cũ, không tạo trùng


def test_no_evidence_no_mr_but_explains(env):
    toy, c, client, sent, out = env
    o, st = run(toy, c, client, out, client.issues[3], NOOP)
    assert o.verdict == "unconfirmed" and not o.result.proposed and o.mr is None and not client.mrs
    assert "fixassist/issue-3" not in toy.git("branch", "--list", "fixassist/*")
    text = sent[0][0]
    assert text.startswith("Issue #3 · chưa tạo MR") and "test tái hiện lỗi vẫn FAIL" in text


def test_ignored_test_dir_is_not_forced(env):
    toy, c, client, sent, out = env
    (toy.path / ".gitignore").write_text("tests\n")                  # như llm-demo-service: bỏ qua thư mục tests/
    toy.git("add", ".gitignore")
    toy.git("commit", "-qm", "ignore tests")
    toy.git("branch", "-f", "dev", "HEAD")
    o, _ = run(toy, c, client, out, client.issues[3], FIX)
    assert o.mr and not o.test_in_repo
    files = toy.git("show", "--name-only", "--format=", "fixassist/issue-3").split()
    assert files == ["m/calc.py"]                                                 # không ép thêm file test
    desc = client.mrs[1]["description"]
    assert "không commit" in desc and "Test repro do bot viết" in desc and "parse_money" in desc
