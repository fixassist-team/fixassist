"""LLM cho agent LangChain (mode agentic): tạo chat model từ cfg.llm và chạy một vòng ReAct với tool."""
from __future__ import annotations
import logging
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
    return ChatOpenAI(model=cfg.llm.model, base_url=cfg.llm.base_url, api_key=cfg.llm.api_key or "ollama",
                      temperature=cfg.llm.temperature, max_tokens=cfg.llm.max_tokens, timeout=TIMEOUT, max_retries=2)


def _text(m) -> str:
    return str(m.text or "")        # langchain-core ≥1.0: .text là property


def run_agent(llm, tools: list, prompt: str, max_steps: int, name: str = "agent") -> tuple[str, int]:
    """Chạy agent tới khi trả lời cuối hoặc hết `max_steps` bước graph. Trả (câu trả lời cuối, tổng token)."""
    from langchain.agents import create_agent
    from langchain_core.messages import AIMessage
    from langgraph.errors import GraphRecursionError
    agent = create_agent(llm, tools, name=name)
    msgs: list = []
    try:
        for st in agent.stream({"messages": [{"role": "user", "content": prompt}]}, {"recursion_limit": max_steps},
                               stream_mode="values"):
            msgs = st["messages"]
    except GraphRecursionError:
        log.warning("%s hết %d bước, dùng kết quả đến thời điểm này", name, max_steps)
    ais = [m for m in msgs if isinstance(m, AIMessage)]
    text = next((_text(m) for m in reversed(ais) if not m.tool_calls), "")
    tokens = sum((m.usage_metadata or {}).get("total_tokens", 0) for m in ais)
    log.info("%s: %d lượt LLM, %d lần gọi tool, %d tokens", name, len(ais), sum(len(m.tool_calls) for m in ais), tokens)
    return text, tokens
