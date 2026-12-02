"""Mail shadow từ template prompts/mail_v1.md.j2. Harness điền số liệu và kết luận; các ô chữ (bot đã kiểm tra,
đã chứng minh, còn chưa đạt, nhận định, gợi ý) lấy từ explain.describe đã lưu trong BugResult.explanation."""
from __future__ import annotations
import html as html_lib, re
from pathlib import Path
from ..schema import BugResult, Gate2Result
from .commits import FixCommit
from .explain import fields_of, pass_counts
from .report import ICON

TEMPLATE = Path(__file__).resolve().parents[2] / "prompts" / "mail_v1.md.j2"     # owner #2
FIX_TEMPLATE = TEMPLATE.with_name("mail_fix_v1.md.j2")                                  # chế độ vá bug (ci/intake.py)
VERDICT_ICON = {"evidence": "✅", "regressed": "⚠️", "unconfirmed": "❓", "no_repro": "⚪", "error": "⚪"}
VERDICT_WORD = {"evidence": "có bằng chứng sửa đúng", "regressed": "sửa được nhưng làm hỏng hành vi cũ",
                "unconfirmed": "chưa xác nhận được", "no_repro": "không tự tạo được test tái hiện",
                "error": "lỗi môi trường khi chạy test"}
IMPACT = {"LOW": "Không đổi tham số của hàm/class công khai nào, nên code khác gọi tới không bị ảnh hưởng.",
          "REVIEW": "Có đổi tham số hoặc khai báo, các chỗ gọi tìm được vẫn tương thích. Nên liếc qua:",
          "HIGH": "Có chỗ gọi có thể bị lỗi, cần kiểm tra:",
          "INCONCLUSIVE": "Không phân tích chắc chắn được (gọi động hoặc không rõ kiểu). Nên tự kiểm tra:"}
MAX_IMPACT = 6
PRE_STYLE = "background:#f6f8fa;padding:8px;overflow-x:auto;font-size:12px;border-radius:4px"
QUOTE_STYLE = "border-left:4px solid #d0d7de;margin:0;padding:4px 12px;background:#f6f8fa"

# (kết luận | "skipped", commit, kết quả verify | None, lý do bỏ qua)
Item = tuple[str, FixCommit, "BugResult | None", str]


def impact(g2: Gate2Result | None) -> dict | None:
    if g2 is None:
        return None
    details = [re.sub(r"^(LOW|REVIEW|HIGH|INCONCLUSIVE):\s*", "", x) for x in g2.reasons if not x.startswith("LOW")]
    if len(details) > MAX_IMPACT:
        details = details[:MAX_IMPACT] + [f"… và {len(details) - MAX_IMPACT} mục khác (xem report kỹ thuật)"]
    return {"icon": ICON[g2.label], "sentence": IMPACT[g2.label], "details": details}


def headline(commits: list[dict], imp: dict | None) -> tuple[str, str]:
    review = [c for c in commits if c["key"] in ("unconfirmed", "regressed")]
    ev = [c for c in commits if c["key"] == "evidence"]
    if len(review) == 1 and len(commits) == 1:
        c = review[0]
        short, sentence = "1 commit cần xem lại", (f"Chưa xác nhận được commit sửa lỗi: {c['passed']}/{c['total']} "
                                                   f"kiểm tra đạt, còn {c['total'] - c['passed']} điểm cần xem lại.")
    elif review:
        short = f"{len(review)} commit cần xem lại"
        sentence = f"{len(review)}/{len(commits)} commit sửa lỗi cần xem lại, {len(ev)} commit có bằng chứng sửa đúng."
    elif ev and len(ev) == len(commits):
        short = f"{len(ev)} commit đã có bằng chứng"
        sentence = "Commit sửa lỗi có bằng chứng sửa đúng." if len(ev) == 1 else \
            f"Cả {len(ev)} commit sửa lỗi đều có bằng chứng sửa đúng."
    elif commits:
        short = "chưa xác nhận được"
        sentence = f"Bot chưa tự tạo được kiểm tra cho {len(commits) - len(ev)}/{len(commits)} commit sửa lỗi."
    else:
        short, sentence = "chỉ kiểm tra ảnh hưởng", "MR không có commit sửa lỗi được kiểm tra; bot chỉ xem ảnh hưởng tới code khác."
    if imp and imp["icon"] == ICON["HIGH"]:
        sentence += " Có chỗ gọi hàm cần kiểm tra."
    return short, sentence


def context(mr: dict, g2: Gate2Result | None, items: list[Item], report_md: str, greeting: str = "") -> dict:
    commits = []
    for key, c, r, _ in items:
        if key == "skipped" or r is None:
            continue
        passed, total = pass_counts(r)
        commits.append({"key": key, "icon": VERDICT_ICON[key], "verdict": VERDICT_WORD[key], "subject": c.subject,
                        "sha": c.sha[:8], "passed": passed, "total": total,
                        "test_code": r.patch.test_code if r.patch else "", **fields_of(r)})
    imp = impact(g2)
    short, sentence = headline(commits, imp)
    return {"mr": {"iid": mr["iid"], "title": mr.get("title", ""), "url": mr.get("web_url", ""),
                   "author": (mr.get("author") or {}).get("username", "?"), "target": mr.get("target_branch", "")},
            "greeting": greeting, "headline": short, "headline_sentence": sentence, "impact": imp, "commits": commits,
            "skipped": [{"subject": c.subject, "reason": why.split(":")[0].split("(")[0].strip()}
                        for key, c, _, why in items if key == "skipped"],
            "report_md": report_md}


def render_markdown(ctx: dict, template: Path = TEMPLATE) -> str:
    from jinja2 import Environment
    env = Environment(trim_blocks=True, lstrip_blocks=True, autoescape=False)
    md = env.from_string(template.read_text(encoding="utf-8")).render(**ctx)
    return re.sub(r"\n{3,}", "\n\n", md).strip() + "\n"


def to_html(md: str) -> str:
    """Markdown (bỏ dòng tiêu đề) → HTML cho Gmail: không hỗ trợ <details> → tiêu đề đậm; style inline."""
    body = md.split("\n", 1)[1] if "\n" in md else ""
    body = re.sub(r"<details><summary>(.*?)</summary>", r"\n**\1**\n", body).replace("</details>", "")
    try:
        import markdown
        out = markdown.markdown(body, extensions=["fenced_code", "tables"])
    except ImportError:
        out = f"<pre>{html_lib.escape(body)}</pre>"
    return out.replace("<pre>", f'<pre style="{PRE_STYLE}">').replace("<blockquote>", f'<blockquote style="{QUOTE_STYLE}">')


def build(mr: dict, g2: Gate2Result | None, items: list[Item], report_md: str) -> tuple[str, str]:
    """(text, html). Dòng đầu của text là tiêu đề mail."""
    md = render_markdown(context(mr, g2, items, report_md))
    return md, to_html(md)


FIX_HEADLINE = {
    "evidence": ("đã tạo MR có bằng chứng", "Bot đã sửa lỗi và tạo merge request !{mr}: test tái hiện lỗi FAIL trước bản vá, "
                 "PASS sau bản vá."),
    "regressed": ("chưa tạo MR", "Bot có bản vá làm hết lỗi nhưng làm hỏng một hành vi cũ, nên chưa tạo merge request."),
    "unconfirmed": ("chưa tạo MR", "Bot có bản vá nhưng test tái hiện lỗi vẫn FAIL sau bản vá, nên chưa tạo merge request."),
    "no_repro": ("cần thêm mô tả", "Bot chưa tái hiện được lỗi từ mô tả (chưa viết được test FAIL trên code hiện tại). "
                 "Hãy bổ sung input mẫu, kết quả mong đợi hoặc log."),
    "error": ("chưa tạo MR", "Bản vá không áp được hoặc gặp lỗi môi trường khi chạy test."),
}


def build_fix(issue: dict, mr: dict | None, branch: str, r: BugResult, key: str, files: list[str],
              g2: Gate2Result | None) -> tuple[str, str]:
    """(text, html) của mail chế độ vá bug. `mr` = MR đã tạo/cập nhật (None khi không tạo: chưa đủ bằng chứng/dry-run)."""
    passed, total = pass_counts(r)
    short, sentence = FIX_HEADLINE[key]
    if mr:
        short = f"đã tạo MR !{mr['iid']} có bằng chứng"
    sentence = sentence.format(mr=mr["iid"] if mr else "?")
    if key == "evidence" and not mr:
        short, sentence = "bản vá có bằng chứng (chưa tạo MR)", "Bot đã có bản vá kèm bằng chứng; lượt này chạy thử nên chưa tạo MR."
    imp = impact(g2)
    if imp and imp["icon"] == ICON["HIGH"]:
        sentence += " Có chỗ gọi hàm cần kiểm tra."
    ctx = {"issue": {"iid": issue["iid"], "title": issue.get("title", ""), "url": issue.get("web_url", ""),
                     "author": (issue.get("author") or {}).get("username", "bạn")},
           "mr": {"iid": mr["iid"], "url": mr.get("web_url", ""), "branch": branch} if mr else None,
           "greeting": "", "headline": short, "headline_sentence": sentence, "icon": VERDICT_ICON[key], "key": key,
           "verdict": VERDICT_WORD[key], "passed": passed, "total": total, "files": files, "impact": imp,
           **fields_of(r)}
    md = render_markdown(ctx, FIX_TEMPLATE)
    return md, to_html(md)
