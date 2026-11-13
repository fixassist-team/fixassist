"""Validator agent (mode agentic): độc lập với fixer, sinh check pytest qua tool `propose_check`.
Chỉ được chạy thử trên B (`run_on_base`), không bao giờ trên S → không thể chỉnh check cho khớp patch."""
from __future__ import annotations
import logging
from pathlib import Path
from langchain_core.tools import tool
from ..config import Config
from ..schema import BugSpec, GeneratedCheck
from ..validate.generated import KINDS, lint_check, probe_on_base
from .llm import chat_model, run_agent
from .tools import guarded, make_read_tools

log = logging.getLogger(__name__)
PROMPT = (Path(__file__).resolve().parents[2] / "prompts" / "validator_v1.txt").read_text(encoding="utf-8")  # owner #2
MAX_STEPS = 40
MAX_CHECKS = 5
MAX_PROBES = 8


def make_check_tools(cfg: Config, workdir: Path, changed: list[str], checks: list[GeneratedCheck]) -> list:
    """Tool ghi check vào `checks` (lint ngay, báo lý do từ chối để agent sửa) và chạy thử trên B."""
    probes = 0

    @tool
    @guarded
    def propose_check(kind: str, code: str, rationale: str, target: str = "") -> str:
        """Register a pytest check; the system runs it on the original code and on the patched code.
        kind: 'repro' (FAILS on the original code, PASSES once the bug is fixed) | 'preserve' (behavior to keep: PASSES before and after)
        | 'caller' (callers of the changed functions still work: PASSES before and after).
        code: a complete pytest file. rationale: what the check verifies. target: the symbol/caller it targets."""
        if kind not in KINDS:
            return f"REJECTED: kind must be one of {KINDS}"
        if sum(c.valid is not False for c in checks) >= MAX_CHECKS:
            return f"REJECTED: already have {MAX_CHECKS} checks, finish now"
        reason = lint_check(code, changed)
        c = GeneratedCheck(kind=kind, code=code, rationale=rationale, target=target)
        if reason:
            c.valid, c.reject_reason = False, f"lint: {reason}"
        checks.append(c)
        return f"REJECTED ({reason}). Fix it and propose again." if reason else f"Accepted check #{len(checks)} ({kind})."

    @tool
    @guarded
    def run_on_base(code: str) -> str:
        """Run a pytest file on the ORIGINAL code (patch not applied). Returns PASS/FAIL with the log.
        Use it to make sure repro checks FAIL and preserve/caller checks PASS before propose_check."""
        nonlocal probes
        reason = lint_check(code)
        if reason:
            return f"REJECTED ({reason})"
        if probes >= MAX_PROBES:
            return "REJECTED: no test runs left"
        probes += 1
        r = probe_on_base(cfg, workdir, code)
        return f"{'PASS' if r.passed else 'FAIL'} (rc={r.returncode})\n{r.log_tail[-800:]}"

    return [propose_check, run_on_base]


def generate_checks(cfg: Config, bug: BugSpec, workdir: Path, diff: str, changed: list[str],
                    llm=None) -> tuple[list[GeneratedCheck], int, int]:
    """Trả (check đã đề xuất — gồm cả check bị lint từ chối, tokens, số tool call). Check chưa chạy: valid=None."""
    checks: list[GeneratedCheck] = []
    tools = make_read_tools(workdir, cfg.scope_dirs) + make_check_tools(cfg, workdir, changed, checks)
    prompt = PROMPT.format(issue=bug.issue_text, diff=diff, changed=", ".join(changed) or "(unknown)",
                           max_checks=MAX_CHECKS)
    _, tokens, calls = run_agent(llm or chat_model(cfg), tools, prompt, MAX_STEPS, name="validator")
    log.info("%s validator: %d check đề xuất, %d bị lint từ chối", bug.id, len(checks),
             sum(c.valid is False for c in checks))
    return checks, tokens, calls
