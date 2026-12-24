"""Tests for bounded conversation context."""
import pytest
from mika.brain.context import build_messages
from mika.brain.models import ChatMessage

def test_context_adds_system_and_current_user_message() -> None:
    result = build_messages("Be helpful.", [ChatMessage("user", "old")], "hello")
    assert [(m.role, m.content) for m in result] == [
        ("system", "Be helpful."), ("user", "old"), ("user", "hello")]

def test_context_keeps_only_recent_history() -> None:
    history = [ChatMessage("user", str(i)) for i in range(5)]
    result = build_messages("system", history, "now", max_history_messages=2)
    assert [m.content for m in result] == ["system", "3", "4", "now"]

def test_context_rejects_empty_input() -> None:
    with pytest.raises(ValueError):
        build_messages("system", [], " ")
