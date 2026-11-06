"""Agent v0 (TODO #3): procedural — đọc file liên quan → prompt → parse diff + test.
Giữ giao diện propose_patch(); bên trong tự do thay đổi.
"""
from __future__ import annotations
from pathlib import Path
from ..config import Config
from ..schema import BugSpec, Patch

PROMPT = """Bạn là kỹ sư sửa lỗi. Mô tả lỗi:
{issue}

Mã nguồn liên quan:
{code}

{feedback}
Trả về đúng 2 khối:
```diff
<unified diff, đường dẫn tương đối repo>
```
```python
# test pytest tái hiện lỗi: phải FAIL trên code hiện tại và PASS sau khi sửa
```"""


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
        import anthropic
        client = anthropic.Anthropic(base_url=cfg.llm.base_url, api_key=cfg.llm.api_key)
        r = client.messages.create(model=cfg.llm.model, max_tokens=cfg.llm.max_tokens, temperature=cfg.llm.temperature,
                                   messages=[{"role": "user", "content": prompt}])
        text = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
        return text, r.usage.input_tokens + r.usage.output_tokens
    from openai import OpenAI
    client = OpenAI(base_url=cfg.llm.base_url, api_key=cfg.llm.api_key or "ollama")
    r = client.chat.completions.create(model=cfg.llm.model, temperature=cfg.llm.temperature,
                                       max_tokens=cfg.llm.max_tokens,
                                       messages=[{"role": "user", "content": prompt}])
    return r.choices[0].message.content or "", (r.usage.total_tokens if r.usage else 0)


def propose_patch(cfg: Config, bug: BugSpec, workdir: Path, feedback: str = "", attempt: int = 1) -> Patch:
    text, tok = call_llm(cfg, build_prompt(bug, workdir, feedback))
    diff, test = parse_response(text)
    return Patch(bug_id=bug.id, diff=diff, test_code=test, rationale=text[:2000], attempt=attempt, tokens=tok)
