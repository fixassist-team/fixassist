"""Bước 0/1: sandbox, commit fix → bug, verify (validator giả, git/pytest/Cổng 1/2 chạy thật), shadow (remote giả)."""
import functools
import pytest

pytest.importorskip("langgraph")
from fixassist.ci import shadow  # noqa: E402
from fixassist.ci import verify as verify_mod  # noqa: E402
from fixassist.ci.commits import FixCommit, commit_bug, commit_diff, fix_commits, patch_key, vague_reason  # noqa: E402
from fixassist.ci.sandbox import ensure_sandbox, is_sandbox, make_sandbox  # noqa: E402
from fixassist.ci.explain import build_prompt, failing_tests, fieapp_of, parse, pass_counts  # noqa: E402
from fixassist.gate1_bsg.gate import sandbox_env  # noqa: E402
from fixassist.schema import GeneratedCheck  # noqa: E402
from test_validate import FIX, PRESERVE, REPRO, cfg  # noqa: E402

MSG = "fix(calc): parse_money đọc sai số có dấu chấm hàng nghìn như '1.234.567'"


def commit(toy, msg, files):
    for f, (old, new) in files.items():
        p = toy.path / f
        p.write_text(p.read_text().replace(old, new) if old else new)
    toy.git("add", "-A")
    toy.git("commit", "-qm", msg)
    return toy.git("rev-parse", "HEAD").strip()


EV_FIELDS = '{"checked": "Bot thử đọc số có dấu chấm hàng nghìn.", "proved": "Trước commit ra 1; sau commit ra 1234567."}'


def fake_explainer(cfg_, r, verdict, message, diff):
    return (EV_FIELDS, 5) if verdict == "evidence" else ("", 0)


def fake_validator(checks):
    def validator(c, b, wd, diff, changed):
        return [GeneratedCheck(kind, code) for kind, code in checks], 7, 3
    return validator


@pytest.fixture
def history(toy, tmp_path_factory):
    """B → fix thật → 'fix bug' (mơ hồ) → fix chỉ sửa .txt → feat; trả về (toy, sandbox, các sha)."""
    shas = [commit(toy, MSG, {"m/calc.py": FIX}),
            commit(toy, "fix bug", {"m/use.py": ("sum(", "sum(  ")}),
            commit(toy, "fix: prompt trả lời sai định dạng ngày tháng", {"prompt.txt": ("", "x\n")}),
            commit(toy, "feat: thêm hàm fmt2", {"m/calc.py": ("def fmt", "def fmt2(n):\n    return n\n\n\ndef fmt")})]
    sb = make_sandbox(toy.path, tmp_path_factory.mktemp("sandbox") / "sb")   # ngoài repo toy
    return toy, sb, shas


def test_sandbox_guard(history):
    toy, sb, _ = history
    assert is_sandbox(sb) and not is_sandbox(toy.path)
    with pytest.raises(SystemExit):
        ensure_sandbox(toy.path)                                   # repo gốc → từ chối
    assert toy.git("status", "--porcelain") == ""                  # repo gốc không bị đổi


def test_fix_commits_and_filters(history):
    toy, sb, shas = history
    cs = fix_commits(sb, f"{toy.B}..{shas[-1]}")
    assert [c.sha for c in cs] == shas[:3]                          # feat bị loại, cũ trước mới sau
    bug, skip = commit_bug(sb, cs[0], "toy")
    assert not skip and bug.B == toy.B and bug.G == shas[0] and bug.files == ["m/calc.py"] and bug.issue_text == MSG
    assert "chung chung" in commit_bug(sb, cs[1], "toy")[1]
    assert ".py" in commit_bug(sb, cs[2], "toy")[1]
    assert "quá lớn" in commit_bug(sb, cs[0], "toy", max_lines=1)[1]


def test_vague_reason():
    assert vague_reason(FixCommit("x", "fix: minor bug"))
    assert vague_reason(FixCommit("x", "fix(split): typo"))
    assert vague_reason(FixCommit("x", "fix: route by type"))       # 3 từ, không có body
    assert "hành vi" in vague_reason(FixCommit("x", "fix: restore langfuse dropped in merge"))
    assert "hành vi" in vague_reason(FixCommit("x", "fix: fix vul caused by packages, libs"))
    assert "hành vi" in vague_reason(FixCommit("x", "fix: rename some variable in claim agent"))
    assert "hành vi" in vague_reason(FixCommit("x", "fix: resolve merge conflict in graph.py"))
    assert not vague_reason(FixCommit("x", "fix(AccidentClaimAgent): chấm dứt nhiễu trên hồ sơ bệnh + khâu merge contract"))
    assert not vague_reason(FixCommit("x", "fix: route", "Bug: flow_type=SPLIT bị bỏ qua khi gọi"))
    assert not vague_reason(FixCommit("x", "fix(split): route SplitLLM by flow_type"))


def test_patch_key_survives_rebase_not_amend(history):
    toy, sb, shas = history
    c = fix_commits(sb, f"{toy.B}..{shas[0]}")[0]
    toy.git("checkout", "-q", "-b", "other", toy.B)
    commit(toy, "chore: commit khác làm đổi base", {"README": ("", "r\n")})
    toy.git("cherry-pick", shas[0])                                 # cùng patch, khác cha
    toy.git("commit", "-q", "--amend", "-m", MSG + " (sửa message)")
    amended = toy.git("rev-parse", "HEAD").strip()
    sb2 = make_sandbox(toy.path, sb.parent / "sb2")
    rebased = FixCommit(amended, c.subject, c.body)
    k, k2 = patch_key(sb, c), patch_key(sb2, rebased)
    assert k.split("-")[0] == k2.split("-")[0]                      # patch-id giữ nguyên
    assert k != patch_key(sb2, FixCommit(amended, MSG + " (sửa message)"))


def test_verify_evidence_and_unconfirmed(history):
    toy, sb, shas = history
    c = cfg(toy, 1)
    c.repo = str(sb)
    bug, _ = commit_bug(sb, fix_commits(sb, f"{toy.B}..{shas[0]}")[0], "toy")
    r = verify_mod.verify(c, bug, commit_diff(sb, shas[0]), explainer=fake_explainer,
                          validator=fake_validator([("repro", REPRO), ("preserve", PRESERVE)]))
    assert verify_mod.verdict(r) == "evidence" and r.proposed and r.fixed is None
    assert r.patch.test_code == REPRO and r.gate2.label == "LOW" and r.patch.tokens == 7 + 5
    assert pass_counts(r) == (2, 2)
    md = verify_mod.verify_markdown(r, MSG)
    assert "✅" in md and "Test repro do bot viết" in md and "**Đã chứng minh:** Trước commit ra 1" in md

    toy.git("checkout", "-q", toy.B)                                # diff "không sửa được lỗi" tính trên code lỗi
    noop = toy.diff("return int(float(s))", "return int(float(s.strip()))")
    seen = []

    def explainer(cfg_, r, verdict, message, diff):
        seen.append((failing_tests(r), message, verdict))
        return ('{"checked": "Đọc số có dấu chấm.", "still_wrong": ["Số 1.234.567 phải ra 1234567: sau commit vẫn ra 1."],'
                ' "assessment": "Có thể commit chưa xử lý dấu chấm.", "next_step": "Xem lại parse_money."}'), 11
    r2 = verify_mod.verify(c, bug, noop, explainer=explainer, validator=fake_validator([("repro", REPRO)]))
    assert verify_mod.verdict(r2) == "unconfirmed" and not r2.proposed
    (chk, fails), msg, v = seen[0][0][0], seen[0][1], seen[0][2]
    assert msg == MSG and v == "unconfirmed" and [n for n, _ in fails] == ["test_r"] and chk.kind == "repro"
    assert fieapp_of(r2)["still_wrong"] == ["Số 1.234.567 phải ra 1234567: sau commit vẫn ra 1."]
    assert r2.patch.tokens == 7 + 11 and pass_counts(r2) == (0, 1)
    md2 = verify_mod.verify_markdown(r2, MSG)
    assert "**Còn chưa đạt:**" in md2 and "**Nhận định của bot:** Có thể commit" in md2 and "**Gợi ý:**" in md2
    prompt = build_prompt(r2, "unconfirmed", MSG, noop)
    assert "test_r" in prompt and MSG in prompt and "0/1 test đạt" in prompt
    r3 = verify_mod.verify(c, bug, commit_diff(sb, shas[0]), explainer=fake_explainer,
                           validator=fake_validator([("preserve", PRESERVE)]))
    assert verify_mod.verdict(r3) == "no_repro"


def test_shadow_process_mr_dedups(history, monkeypatch):
    toy, sb0, shas = history
    tmp_path = sb0.parent
    toy.git("branch", "dev", toy.B)
    toy.git("update-ref", "refs/merge-requests/5/head", shas[-1])
    sb = make_sandbox(toy.path, tmp_path / "sb_bot", remote=str(toy.path))
    c = cfg(toy, 1)
    c.repo, c.results_dir = str(sb), str(tmp_path / "out")
    monkeypatch.setattr(shadow, "verify", functools.partial(verify_mod.verify, explainer=fake_explainer,
                                                            validator=fake_validator([("repro", REPRO)])))
    notes = []
    monkeypatch.setattr(shadow, "notify", lambda text, to=(), html="": notes.append((text, to, html)))
    st = shadow.State(tmp_path / "state.json")
    mr = {"iid": 5, "target_branch": "dev", "title": "Sửa parse_money", "web_url": "u", "author": {"username": "dev1"}}
    report = shadow.process_mr(c, mr, st, tmp_path / "out", run_verify=True)
    assert "Cổng 2 !5" in report and "✅" in report and "bỏ qua" in report and "chung chung" in report
    assert len(notes) == 1
    mail = notes[0][0]
    assert mail.splitlines()[0] == "MR !5 · 1 commit đã có bằng chứng · Sửa parse_money"
    assert "**Tóm lại:** Commit sửa lỗi có bằng chứng sửa đúng." in mail and "🟢 Không đổi tham số" in mail
    assert "### ✅ " + MSG in mail and "**Kết quả:** 1/1 kiểm tra đạt sau commit." in mail
    assert "**Đã chứng minh:** Trước commit ra 1; sau commit ra 1234567." in mail and "Còn chưa đạt" not in mail
    assert "### Commit không kiểm tra" in mail and "tiêu đề chung chung" in mail
    assert "from m.calc import" not in mail and "```" not in mail              # không kèm report/code
    html = notes[0][2]
    assert "<blockquote style=" in html and "<details>" not in html and "MR !5 ·" not in html
    assert (tmp_path / "out" / "reports" / f"mr5_{shas[-1][:8]}.md").exists()
    assert sum(v["verdict"] == "evidence" for v in st.done.values()) == 1
    assert shadow.process_mr(c, mr, st, tmp_path / "out", run_verify=True) == ""   # không có gì mới
    assert toy.git("status", "--porcelain") == ""


def test_shadow_merged_mr_uses_diff_refs(history, monkeypatch):
    toy, sb0, shas = history
    toy.git("branch", "dev", shas[-1])                              # dev đã chứa MR → merge-base = head
    toy.git("update-ref", "refs/merge-requests/7/head", shas[-1])
    sb = make_sandbox(toy.path, sb0.parent / "sb_hist", remote=str(toy.path))
    c = cfg(toy, 1)
    c.repo = str(sb)
    monkeypatch.setattr(shadow, "verify", functools.partial(verify_mod.verify,
                                                            validator=fake_validator([("repro", REPRO)])))
    monkeypatch.setattr(shadow, "notify", lambda *a, **k: pytest.fail("history không được gửi thông báo"))
    mr = {"iid": 7, "target_branch": "dev", "title": "đã merge"}
    empty = shadow.process_mr(c, mr, shadow.State(sb0.parent / "s1.json"), sb0.parent / "o1", True, send=False)
    assert "fix_" not in empty                                      # không có diff_refs → diff rỗng, không commit nào
    mr["diff_refs"] = {"base_sha": toy.B, "head_sha": shas[-1]}
    report = shadow.process_mr(c, mr, shadow.State(sb0.parent / "s2.json"), sb0.parent / "o2", True, send=False)
    assert "✅" in report and f"`{toy.B[:8]}..{shas[-1][:8]}`" in report
    mr["iid"] = 8                                                   # MR cũ mất refs/merge-requests/8/head
    report = shadow.process_mr(c, mr, shadow.State(sb0.parent / "s3.json"), sb0.parent / "o3", True, send=False)
    assert "✅" in report


def test_notify_payload_adds_mail_fieapp_only_when_set(monkeypatch):
    monkeypatch.delenv("FIXASSIST_NOTIFY_TO", raising=False)
    monkeypatch.delenv("FIXASSIST_NOTIFY_SECRET", raising=False)
    assert shadow.notify_payload("x") == {"text": "x"}              # Google Chat: không có trường lạ
    monkeypatch.setenv("FIXASSIST_NOTIFY_TO", "a@example.com,b@gmail.com")
    monkeypatch.setenv("FIXASSIST_NOTIFY_SECRET", "s3")
    assert shadow.notify_payload("x") == {"text": "x", "to": "a@example.com,b@gmail.com", "secret": "s3"}


def test_notify_payload_html_only_for_mail(monkeypatch):
    monkeypatch.delenv("FIXASSIST_NOTIFY_TO", raising=False)
    assert "html" not in shadow.notify_payload("x", [], "<b>x</b>")              # webhook chat: không có html
    monkeypatch.setenv("FIXASSIST_NOTIFY_TO", "me@example.com")
    assert shadow.notify_payload("x", [], "<b>x</b>")["html"] == "<b>x</b>"


def test_parse_fieapp_tolerates_noise():
    f = parse('Đây là kết quả:\n```json\n{"checked": " x ", "still_wrong": "không phải list", "extra": 1}\n```')
    assert f["checked"] == "x" and f["still_wrong"] == [] and f["proved"] == "" and "extra" not in f
    assert parse("không có json")["checked"] == ""


def test_mr_people_emails(monkeypatch):
    mr = {"author": {"username": "user2"}, "reviewers": [{"username": "reviewer1"}, {"username": "user2"}]}
    monkeypatch.delenv("FIXASSIST_EMAIL_DOMAIN", raising=False)
    assert shadow.mr_people_emails(mr) == []                        # không đặt domain → không gửi người khác
    monkeypatch.setenv("FIXASSIST_EMAIL_DOMAIN", "@example.com")
    monkeypatch.setenv("FIXASSIST_EMAIL_MAP", "reviewer1=reviewer1@other.example")
    assert shadow.mr_people_emails(mr) == ["user2@example.com", "reviewer1@other.example"]
    monkeypatch.setenv("FIXASSIST_NOTIFY_TO", "me@example.com,user2@example.com")
    assert shadow.notify_payload("x", shadow.mr_people_emails(mr))["to"] == "me@example.com,user2@example.com,reviewer1@other.example"


def test_shrink_diff_keeps_py_drops_data():
    py = "diff --git a/m/a.py b/m/a.py\n--- a/m/a.py\n+++ b/m/a.py\n@@ -1 +1 @@\n-x = 1\n+x = 2\n"
    data = "diff --git a/r/map.json b/r/map.json\nnew file mode 100644\n--- /dev/null\n+++ b/r/map.json\n@@ -0,0 +1,3 @@\n" \
           + "+{\n+ \"a\": 1\n+}\n"
    s = verify_mod.shrink_diff(py + data)
    assert s.startswith(py) and "+3/-0" in s and "\"a\"" not in s


def test_sandbox_env_hides_secrets(toy, monkeypatch):
    monkeypatch.setenv("GITLAB_TOKEN", "t")
    monkeypatch.setenv("FIXASSIST_LLM_KEY", "k")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "s")
    monkeypatch.setenv("PATH_EXTRA_OK", "1")
    env = sandbox_env(cfg(toy))
    assert not {"GITLAB_TOKEN", "FIXASSIST_LLM_KEY", "AWS_SECRET_ACCESS_KEY"} & set(env)
    assert env["PATH_EXTRA_OK"] == "1" and "PATH" in env
