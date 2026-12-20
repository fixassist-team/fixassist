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
PROMPT = (Path(__file__).resolve().parents[2] / "prompts" / "validator_v2.txt").read_text(encoding="utf-8")  # owner #2
MAX_STEPS = 40
MAX_CHECKS = 5
MAX_PROBES = 8
NUDGE = ("You have not proposed a repro check yet. Call propose_check NOW for the test that FAILED on the original code "
         "with run_on_base (kind='repro'); do not read more code.")
FOLLOWUP = ("The patch was revised (the repository still contains the ORIGINAL code):\n```diff\n{diff}\n```\n"
            "Functions changed by the patch: {changed}\n{rejected}"
            "There is still no valid repro check. Propose checks again with propose_check (at most {max_checks}), "
            "reusing what you have already read and run.")


def _has_repro(checks: list[GeneratedCheck]) -> bool:
    return any(c.kind == "repro" and c.valid is not False for c in checks)


def make_check_tools(cfg: Config, workdir: Path, changed: list[str], checks: list[GeneratedCheck],
                     failed_probes: list[str] | None = None) -> list:
    """Tool ghi check vào `checks` (lint ngay, báo lý do từ chối để agent sửa) và chạy thử trên B.
    `failed_probes`: code của các lần chạy thử FAIL đúng hợp đồng repro (rc=1) — dự phòng khi agent hết bước."""
    probes = 0

    @tool
    @guarded
    def propose_check(kind: str, code: str, rationale: str, target: str = "", method: str = "") -> str:
        """Register a pytest check; the system runs it on the original code and on the patched code.
        kind: 'repro' (FAILS on the original code, PASSES once the bug is fixed) | 'preserve' (behavior to keep: PASSES before and after)
        | 'caller' (callers of the changed functions still work: PASSES before and after)
        | 'generalize' (like repro but over MANY inputs of the same failure mode / a property / a reference oracle: FAILS on the
          original code and PASSES only when the fix is correct for the general case, not just the described example).
        code: a complete pytest file. rationale: what the check verifies. target: the symbol/caller it targets.
        method: REQUIRED for kind='generalize' — 'property' (asserts an invariant over many inputs), 'differential'
          (compares against an independent reference), or 'literal' (hand-written expected values). Prefer property or
          differential: only those can block a patch; 'literal' is advisory-only because a guessed expected value may be wrong."""
        if kind not in KINDS:
            return f"REJECTED: kind must be one of {KINDS}"
        if kind == "generalize" and not cfg.generalize_enabled:
            return "REJECTED: generalize disabled for this run; propose repro/preserve/caller only."
        if kind == "generalize" and method not in ("property", "differential", "literal"):
            return "REJECTED: generalize needs method='property'|'differential'|'literal' (prefer property/differential)."
        if sum(c.valid is not False for c in checks) >= MAX_CHECKS:
            return f"REJECTED: already have {MAX_CHECKS} checks, finish now"
        reason = lint_check(code, changed)
        c = GeneratedCheck(kind=kind, code=code, rationale=rationale, target=target, method=method)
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
        hint = ""
        if r.returncode == 1 and failed_probes is not None:
            failed_probes.append(code)
            if not _has_repro(checks):
                hint = "\nIf this is the bug described, propose it now: propose_check(kind='repro', ...)."
        return f"{'PASS' if r.passed else 'FAIL'} (rc={r.returncode}){hint}\n{r.log_tail[-800:]}"

    return [propose_check, run_on_base]


def _rejected_text(previous: list[GeneratedCheck]) -> str:
    bad = [c for c in previous if c.valid is False]
    if not bad:
        return ""
    return "Your previous checks were rejected:\n" + "\n".join(
        f"- {c.kind}{' ' + c.target if c.target else ''}: {c.reject_reason[:300]}" for c in bad) + "\n"


def _validator_temp(cfg: Config, samples: int, temperature: float | None) -> float | None:
    """Nhiệt độ cho validator: ưu tiên tham số, rồi cfg.validator_temperature; khi lấy ensemble cần >0 để các mẫu
    khác nhau (nếu đang là 0 thì nâng lên 0.7)."""
    t = temperature if temperature is not None else cfg.validator_temperature
    if samples > 1 and (t is None or t <= 0):
        return 0.7
    return t


def _generate_once(cfg: Config, bug: BugSpec, workdir: Path, diff: str, changed: list[str],
                   llm, history: list | None, previous: list[GeneratedCheck]) -> tuple[list[GeneratedCheck], int, int]:
    checks: list[GeneratedCheck] = []
    failed_probes: list[str] = []
    tools = make_read_tools(workdir, cfg.scope_dirs) + make_check_tools(cfg, workdir, changed, checks, failed_probes)
    if history:
        prompt = FOLLOWUP.format(diff=diff, changed=", ".join(changed) or "(unknown)",
                                 rejected=_rejected_text(previous), max_checks=MAX_CHECKS)
    else:
        prompt = PROMPT.format(issue=bug.issue_text, diff=diff, changed=", ".join(changed) or "(unknown)",
                               max_checks=MAX_CHECKS, turns=MAX_STEPS // 2, max_probes=MAX_PROBES)
    _, tokens, calls = run_agent(llm, tools, prompt, MAX_STEPS, name="validator",
                                 done=lambda _: _has_repro(checks), nudge=NUDGE, history=history)
    if not _has_repro(checks) and failed_probes and not lint_check(failed_probes[-1], changed):
        # hết bước mà chưa đề xuất: lấy lần chạy thử FAIL gần nhất; harness vẫn chấm lại tại B và S như mọi check
        checks.append(GeneratedCheck(kind="repro", code=failed_probes[-1],
                                     rationale="auto: FAILED with run_on_base but was never proposed"))
        log.info("%s validator: tự đề xuất repro từ lần chạy thử FAIL gần nhất", bug.id)
    log.info("%s validator: %d check đề xuất, %d bị lint từ chối", bug.id, len(checks),
             sum(c.valid is False for c in checks))
    return checks, tokens, calls


def generate_checks(cfg: Config, bug: BugSpec, workdir: Path, diff: str, changed: list[str],
                    llm=None, history: list | None = None, previous: list[GeneratedCheck] = (),
                    samples: int | None = None,
                    temperature: float | None = None) -> tuple[list[GeneratedCheck], int, int]:
    """Trả (check đã đề xuất — gồm cả check bị lint từ chối, tokens, số tool call). Check chưa chạy: valid=None.
    `history`: hội thoại validator các lượt trước (cập nhật tại chỗ); `previous`: check lượt trước, đã chấm tại B.
    `samples`>1: lấy ensemble — chạy validator k lần độc lập (nhiệt độ >0), gộp mọi check; chốt chặn theo đa số
    (xem generalize_blocks). Ensemble bỏ qua history (dùng cho đo/thí nghiệm, mặc định cfg.validator_samples=1)."""
    k = samples if samples is not None else cfg.validator_samples
    temp = _validator_temp(cfg, k, temperature)
    if k <= 1:
        model = llm or chat_model(cfg, temperature=temp)
        return _generate_once(cfg, bug, workdir, diff, changed, model, history, previous)
    all_checks: list[GeneratedCheck] = []
    tok_sum = call_sum = 0
    for i in range(k):
        model = chat_model(cfg, temperature=temp)       # mẫu độc lập, không chia sẻ history → đa dạng
        cks, tok, calls = _generate_once(cfg, bug, workdir, diff, changed, model, None, ())
        all_checks += cks
        tok_sum += tok
        call_sum += calls
        log.info("%s validator ensemble mẫu %d/%d: %d check", bug.id, i + 1, k, len(cks))
    return all_checks, tok_sum, call_sum


def stateful_validator(llm=None):
    """Validator dùng cho một lần chạy graph: giữ hội thoại qua các lượt và báo lại check lượt trước bị loại tại B
    (graph chấm `judge_base` ngay trên các object check trả về, nên `previous` đã có kết quả khi lượt sau gọi)."""
    history: list = []
    previous: list[GeneratedCheck] = []

    def validator(cfg: Config, bug: BugSpec, workdir: Path, diff: str, changed: list[str]):
        checks, tokens, calls = generate_checks(cfg, bug, workdir, diff, changed, llm=llm, history=history,
                                                previous=previous)
        previous[:] = checks
        return checks, tokens, calls
    return validator
