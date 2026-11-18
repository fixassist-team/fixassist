"""BlockCacheMiddleware: tag cache_control block-level, không mutate state, không đụng model_settings."""
import pytest

pytest.importorskip("langchain_anthropic")
from langchain_core.messages import HumanMessage, ToolMessage  # noqa: E402
from fixassist.agentic.caching import CACHE, _tag_last_message  # noqa: E402


def test_tags_last_message_block_level_without_mutating():
    msgs = [HumanMessage("prompt"), ToolMessage("tool result", tool_call_id="x")]
    out = _tag_last_message(msgs)
    assert out is not msgs and out[-1] is not msgs[-1]          # bản copy
    assert msgs[-1].content == "tool result"                   # gốc không đổi
    blocks = out[-1].content
    assert isinstance(blocks, list) and blocks[-1]["cache_control"] == CACHE and blocks[-1]["text"] == "tool result"


def test_list_content_tags_only_last_block():
    m = [HumanMessage(content=[{"type": "text", "text": "a"}, {"type": "text", "text": "b"}])]
    out = _tag_last_message(m)
    assert "cache_control" not in out[-1].content[0]            # block đầu không tag
    assert out[-1].content[1]["cache_control"] == CACHE         # chỉ block cuối


def test_empty_and_untaggable_passthrough():
    assert _tag_last_message([]) == []
    assert _tag_last_message([HumanMessage("")])[-1].content == ""   # content rỗng → không tag
