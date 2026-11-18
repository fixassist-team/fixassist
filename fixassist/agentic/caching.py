"""Prompt caching block-level cho endpoint Anthropic-compatible KHÔNG nhận `cache_control` top-level
(vd proxy GLM của GreenNode trả 400 'Unsupported parameter cache_control').

`AnthropicPromptCachingMiddleware` sẵn có đặt `cache_control` vào model_settings (gửi top-level) → proxy từ chối.
Middleware này chỉ tag `cache_control` vào content block (block-level), là form proxy chấp nhận:
  - block cuối của system message (prefix tĩnh, cache xuyên mọi lượt),
  - block cuối của message cuối mỗi request (breakpoint di động → cache phần hội thoại tăng dần).
Mỗi lượt ReAct gửi lại toàn bộ history; caching biến chi phí phần lặp lại từ ~100% về ~10%."""
from __future__ import annotations
from typing import Callable
from langchain.agents.middleware.types import AgentMiddleware, ModelRequest, ModelResponse
from langchain_anthropic.middleware.prompt_caching import _tag_system_message

CACHE = {"type": "ephemeral"}


def _tag_last_message(messages: list) -> list:
    """Đặt cache_control lên block cuối của message cuối (bản copy, không đụng state)."""
    if not messages:
        return messages
    last = messages[-1]
    content = last.content
    if isinstance(content, str):
        if not content:
            return messages
        blocks = [{"type": "text", "text": content, "cache_control": CACHE}]
    elif isinstance(content, list) and content and isinstance(content[-1], dict):
        blocks = content[:-1] + [{**content[-1], "cache_control": CACHE}]
    else:
        return messages                          # dạng content không tag được → bỏ qua, vẫn còn breakpoint system
    return messages[:-1] + [last.model_copy(update={"content": blocks})]


class BlockCacheMiddleware(AgentMiddleware):
    """Caching qua cache_control block-level; an toàn với proxy từ chối cache_control top-level."""

    def __init__(self, min_messages: int = 0):
        super().__init__()
        self.min_messages = min_messages

    def wrap_model_call(self, request: ModelRequest, handler: Callable[[ModelRequest], ModelResponse]):
        if len(request.messages) < self.min_messages:
            return handler(request)
        over: dict = {"messages": _tag_last_message(request.messages)}
        if request.system_message is not None:
            over["system_message"] = _tag_system_message(request.system_message, CACHE)
        return handler(request.override(**over))
