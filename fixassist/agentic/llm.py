"""LLM cho agent LangChain (mode agentic): tạo chat model từ cfg.llm và chạy một vòng ReAct với tool."""
from __future__ import annotations
import logging
from langchain.agents import create_agent
from typing import Callable
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.errors import GraphRecursionError
from ..config import Config

log = logging.getLogger(__name__)
TIMEOUT = 180                   # giây mỗi lần gọi LLM; không đặt thì một request treo sẽ treo cả pipeline
NUDGE_STEPS = 6                 # bước graph cho lượt nhắc lại (đủ 1–2 tool call rồi trả lời)
HISTORY_CHARS = 120_000         # ~30k token: hội thoại nối tiếp dài hơn thì rút gọn kết quả tool cũ nhất
KEEP_CHARS = 1500


def chat_model(cfg: Config, temperature: float | None = None):
    """`temperature`: ghi đè nhiệt độ của cfg (vd validator chạy nhiệt độ thấp cho ổn định, hoặc >0 khi lấy ensemble)."""
    if not cfg.llm.api_key and "localhost" not in cfg.llm.base_url:
        raise RuntimeError(f"Thiếu API key: export {cfg.llm.api_key_env}=...")
    temp = cfg.llm.temperature if temperature is None else temperature
    extra = {"reasoning_effort": cfg.llm.reasoning_effort} if cfg.llm.reasoning_effort else {}
    if cfg.llm.provider == "anthropic":
        from langchain_anthropic import ChatAnthropic   # reasoning_effort="low" cắt thinking (GLM honor param này)
        return ChatAnthropic(model=cfg.llm.model, base_url=cfg.llm.base_url, api_key=cfg.llm.api_key,
                             temperature=temp, max_tokens=cfg.llm.max_tokens,
                             timeout=TIMEOUT, max_retries=2, **extra)
    from langchain_openai import ChatOpenAI
    return ChatOpenAI(model=cfg.llm.model, base_url=cfg.llm.base_url, api_key=cfg.llm.api_key or "ollama",
                      temperature=temp, max_tokens=cfg.llm.max_tokens, timeout=TIMEOUT, max_retries=2,
                      **extra)


def _cache_middleware(llm) -> list:
    """Bật prompt caching block-level cho endpoint Anthropic (giảm chi phí history gửi lại mỗi lượt ReAct).
    Chỉ áp cho ChatAnthropic; provider khác (OpenAI/Ollama) không có block cache_control nên bỏ qua."""
    try:
        from langchain_anthropic import ChatAnthropic
        from .caching import BlockCacheMiddleware
    except ImportError:
        return []
    return [BlockCacheMiddleware()] if isinstance(llm, ChatAnthropic) else []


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


def _stream(agent, messages: list, max_steps: int, name: str) -> list:
    """Chạy tiếp hội thoại `messages` tới trả lời cuối hoặc hết `max_steps` bước graph; trả toàn bộ message."""
    out, seen = list(messages), len(messages)
    try:
        for st in agent.stream({"messages": messages}, {"recursion_limit": max_steps}, stream_mode="values"):
            for m in st["messages"][seen:]:                      # chỉ log message mới
                _log_message(name, m)
            out, seen = st["messages"], len(st["messages"])
    except GraphRecursionError:
        log.warning("%s hết %d bước, dùng kết quả đến thời điểm này", name, max_steps)
    return out


def _final_text(msgs: list) -> str:
    return next((str(m.text or "") for m in reversed(msgs) if isinstance(m, AIMessage) and not m.tool_calls), "")


def _closed(msgs: list) -> list:
    """Bỏ AIMessage cuối còn tool call chưa có kết quả (bị cắt do hết bước): API từ chối hội thoại như vậy."""
    msgs = list(msgs)
    while msgs and isinstance(msgs[-1], AIMessage) and msgs[-1].tool_calls:
        msgs.pop()
    return msgs


def _compact(msgs: list, max_chars: int = HISTORY_CHARS, keep: int = KEEP_CHARS) -> list:
    """Cắt kết quả tool CŨ NHẤT còn `keep` ký tự cho tới khi cả hội thoại ≤ `max_chars`: mỗi lượt LLM gửi lại toàn bộ
    hội thoại, nên lịch sử dài làm lượt sau vừa đắt vừa dễ hết bước. Agent đọc lại được nếu cần."""
    msgs = list(msgs)
    total = sum(len(str(m.content)) for m in msgs)
    for i, m in enumerate(msgs):
        if total <= max_chars:
            break
        text = str(m.content)
        if isinstance(m, ToolMessage) and len(text) > keep:
            short = text[:keep] + f"\n... (older tool result truncated from {len(text)} chars; read again if needed)"
            msgs[i] = m.model_copy(update={"content": short})
            total -= len(text) - len(short)
    return msgs


def run_agent(llm, tools: list, prompt: str, max_steps: int, name: str = "agent",
              done: Callable[[str], bool] | None = None, nudge: str = "",
              history: list | None = None) -> tuple[str, int, int]:
    """Chạy agent tới khi trả lời cuối hoặc hết `max_steps` bước graph. Trả (câu trả lời cuối, tổng token, số tool call).
    `done(text)` sai (vd. model dừng lượt mà không viết gì, hoặc hết bước) → nhắc `nudge` đúng 1 lần, tiếp tục hội thoại.
    `history`: hội thoại lần chạy trước → `prompt` nối tiếp vào đó thay vì bắt đầu lại (rút gọn nếu quá dài);
    được cập nhật tại chỗ.
    Token / tool call / câu trả lời chỉ tính phần mới của lần chạy này."""
    agent = create_agent(llm, tools, name=name, middleware=_cache_middleware(llm))
    start = _compact(_closed(history or []))
    msgs = _stream(agent, start + [HumanMessage(prompt)], max_steps, name)
    if done and not done(_final_text(msgs[len(start):])):
        log.info("%s: câu trả lời cuối chưa đạt → nhắc lại 1 lần", name)
        msgs = _stream(agent, _closed(msgs) + [HumanMessage(nudge)], NUDGE_STEPS, name)
    new = msgs[len(start):]
    ais = [m for m in new if isinstance(m, AIMessage)]
    text = _final_text(new)
    tokens = sum((m.usage_metadata or {}).get("total_tokens", 0) for m in ais)
    cached = sum(((m.usage_metadata or {}).get("input_token_details") or {}).get("cache_read", 0) for m in ais)
    calls = sum(len(m.tool_calls) for m in ais)
    log.info("%s: %d lượt LLM, %d lần gọi tool, %d tokens (%d token input đọc từ cache)",
             name, len(ais), calls, tokens, cached)
    if history is not None:
        history[:] = msgs
    return text, tokens, calls
