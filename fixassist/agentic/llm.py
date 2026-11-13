"""LLM cho agent LangChain (mode agentic): tạo chat model từ cfg.llm và chạy một vòng ReAct với tool."""
from __future__ import annotations
import logging
from langchain.agents import create_agent
from langchain_core.messages import AIMessage, ToolMessage
from langgraph.errors import GraphRecursionError
from ..config import Config

log = logging.getLogger(__name__)
TIMEOUT = 180                   # giây mỗi lần gọi LLM; không đặt thì một request treo sẽ treo cả pipeline


def chat_model(cfg: Config):
    if not cfg.llm.api_key and "localhost" not in cfg.llm.base_url:
        raise RuntimeError(f"Thiếu API key: export {cfg.llm.api_key_env}=...")
    if cfg.llm.provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(model=cfg.llm.model, base_url=cfg.llm.base_url, api_key=cfg.llm.api_key,
                             temperature=cfg.llm.temperature, max_tokens=cfg.llm.max_tokens,
                             timeout=TIMEOUT, max_retries=2)
    from langchain_openai import ChatOpenAI
    extra = {"reasoning_effort": cfg.llm.reasoning_effort} if cfg.llm.reasoning_effort else {}
    return ChatOpenAI(model=cfg.llm.model, base_url=cfg.llm.base_url, api_key=cfg.llm.api_key or "ollama",
                      temperature=cfg.llm.temperature, max_tokens=cfg.llm.max_tokens, timeout=TIMEOUT, max_retries=2,
                      **extra)


def _short(v, n: int = 80) -> str:
    s = " ".join(str(v).split())
    return s if len(s) <= n else s[:n] + "…"


def _log_message(name: str, m) -> None:
    """INFO: agent gọi tool gì / trả lời cuối; DEBUG: kết quả tool."""
    if isinstance(m, AIMessage):
        for tc in m.tool_calls:
            log.info("%s → %s(%s)", name, tc["name"], ", ".join(f"{k}={_short(v, 40)}" for k, v in tc["args"].items()))
        if not m.tool_calls:                                     # finish_reason=length: hết max_tokens (thường do thinking)
            reasoning = ((m.usage_metadata or {}).get("output_token_details") or {}).get("reasoning", "?")
            log.info("%s ✓ trả lời cuối (finish_reason=%s, reasoning_tokens=%s): %s", name,
                     m.response_metadata.get("finish_reason"), reasoning, _short(m.text))
    elif isinstance(m, ToolMessage):
        log.debug("%s ← %s: %s", name, m.name, _short(m.content, 200))


def run_agent(llm, tools: list, prompt: str, max_steps: int, name: str = "agent") -> tuple[str, int, int]:
    """Chạy agent tới khi trả lời cuối hoặc hết `max_steps` bước graph. Trả (câu trả lời cuối, tổng token, số tool call)."""
    agent = create_agent(llm, tools, name=name)
    msgs: list = []
    try:
        for st in agent.stream({"messages": [{"role": "user", "content": prompt}]}, {"recursion_limit": max_steps},
                               stream_mode="values"):
            for m in st["messages"][len(msgs):]:                 # chỉ log message mới
                _log_message(name, m)
            msgs = st["messages"]
    except GraphRecursionError:
        log.warning("%s hết %d bước, dùng kết quả đến thời điểm này", name, max_steps)
    ais = [m for m in msgs if isinstance(m, AIMessage)]
    text = next((str(m.text or "") for m in reversed(ais) if not m.tool_calls), "")
    tokens = sum((m.usage_metadata or {}).get("total_tokens", 0) for m in ais)
    calls = sum(len(m.tool_calls) for m in ais)
    log.info("%s: %d lượt LLM, %d lần gọi tool, %d tokens", name, len(ais), calls, tokens)
    return text, tokens, calls
