"""Fixer agent (mode agentic): tự đọc repo bằng tool chỉ-đọc rồi trả diff. Không viết test — đó là việc của validator."""
from __future__ import annotations
import logging, re, time
from pathlib import Path
from ..config import Config
from ..schema import BugSpec, Patch
from .llm import chat_model, run_agent
from .tools import make_read_tools

log = logging.getLogger(__name__)
PROMPT = (Path(__file__).resolve().parents[2] / "prompts" / "fixer_v2.txt").read_text(encoding="utf-8")   # owner #2
MAX_STEPS = 30                  # bước graph của agent (~2 bước / lần gọi tool)
_DIFF = re.compile(r"```(?:diff|patch)[^\n]*\n(.*?)(?:```|\Z)", re.S)
NUDGE = ("Your final answer does not contain the ```diff block. Reply now with ONLY one ```diff block "
         "(unified diff with --- a/<path> / +++ b/<path> headers), no other text.")


def parse_diff(text: str) -> str:
    """Khối ```diff cuối cùng (agent có thể nháp nhiều lần), chuẩn hoá LF. Precheck sẽ kiểm tra áp được hay không."""
    blocks = _DIFF.findall(text)
    return blocks[-1].replace("\r\n", "\n") if blocks else ""


def propose_patch_agentic(cfg: Config, bug: BugSpec, workdir: Path, feedback: str = "", attempt: int = 1,
                          llm=None) -> Patch:
    """`workdir`: worktree sạch tại B, agent chỉ đọc."""
    fb = f"Feedback from the previous verification:\n{feedback}\n" if feedback else ""
    prompt = PROMPT.format(issue=bug.issue_text, files="\n".join(f"- {f}" for f in bug.files), feedback=fb)
    t0 = time.time()
    text, tokens, calls = run_agent(llm or chat_model(cfg), make_read_tools(workdir, cfg.scope_dirs), prompt,
                                    MAX_STEPS, name="fixer", done=lambda t: bool(parse_diff(t)), nudge=NUDGE)
    diff = parse_diff(text)
    log.info("%s attempt=%d fixer %.1fs → %s", bug.id, attempt, time.time() - t0, "có diff" if diff else "KHÔNG có diff")
    return Patch(bug_id=bug.id, diff=diff, test_code="", rationale=text[:2000], attempt=attempt, tokens=tokens,
                 tool_calls=calls)
