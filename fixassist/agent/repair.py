"""Agent v0 (TODO #3): procedural — đọc file liên quan → prompt → parse diff + test.
Giữ giao diện propose_patch(); bên trong tự do thay đổi.
"""
from __future__ import annotations
from pathlib import Path
from ..config import Config
from ..schema import BugSpec, Patch

PROMPT_FILE = Path(__file__).resolve().parents[2] / "prompts" / "repair_v1.txt"   # owner #2
PROMPT = PROMPT_FILE.read_text()


def build_prompt(bug: BugSpec, workdir: Path, feedback: str = "") -> str:
    code = "\n\n".join(f"# FILE: {f}\n{(workdir / f).read_text()}" for f in bug.files)
    fb = f"Phản hồi lần trước:\n{feedback}\n" if feedback else ""
    return PROMPT.format(issue=bug.issue_text, code=code, feedback=fb)


def parse_response(text: str) -> tuple[str, str]:
    import re
    diff = re.search(r"```diff\n(.*?)```", text, re.S)
    test = re.search(r"```python\n(.*?)```", text, re.S)
    return (diff.group(1) if diff else ""), (test.group(1) if test else "")


def call_llm(cfg: Config, prompt: str) -> tuple[str, int]:
    if not cfg.llm.api_key and "localhost" not in cfg.llm.base_url:
        raise RuntimeError(f"Thiếu API key: export {cfg.llm.api_key_env}=...")
    if cfg.llm.provider == "anthropic":
        from ..agentic.llm import chat_model            # dùng chung client langchain với agentic (so sánh công bằng,
        msg = chat_model(cfg).invoke([{"role": "user", "content": prompt}])   # và xử lý đúng SDK anthropic mới)
        text = str(getattr(msg, "text", None) or msg.content)
        return text, (getattr(msg, "usage_metadata", None) or {}).get("total_tokens", 0)
    from openai import OpenAI
    client = OpenAI(base_url=cfg.llm.base_url, api_key=cfg.llm.api_key or "ollama")
    extra = {"reasoning_effort": cfg.llm.reasoning_effort} if cfg.llm.reasoning_effort else {}   # như agentic
    r = client.chat.completions.create(model=cfg.llm.model, temperature=cfg.llm.temperature,
                                       max_tokens=cfg.llm.max_tokens,
                                       messages=[{"role": "user", "content": prompt}], **extra)
    return r.choices[0].message.content or "", (r.usage.total_tokens if r.usage else 0)


def propose_patch(cfg: Config, bug: BugSpec, workdir: Path, feedback: str = "", attempt: int = 1) -> Patch:
    text, tok = call_llm(cfg, build_prompt(bug, workdir, feedback))
    diff, test = parse_response(text)
    return Patch(bug_id=bug.id, diff=diff, test_code=test, rationale=text[:2000], attempt=attempt, tokens=tok)
