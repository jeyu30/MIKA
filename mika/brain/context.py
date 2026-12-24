"""Build bounded model context from chat history."""
from __future__ import annotations
from collections.abc import Sequence
from mika.brain.models import ChatMessage

def build_messages(system_prompt: str, history: Sequence[ChatMessage], user_text: str,
                   *, max_history_messages: int = 20) -> list[ChatMessage]:
    """Build context while keeping only the most recent user/assistant messages."""
    if not system_prompt.strip():
        raise ValueError("System prompt must not be empty.")
    if not user_text.strip():
        raise ValueError("User message must not be empty.")
    if max_history_messages < 0:
        raise ValueError("max_history_messages must not be negative.")
    recent = [m for m in history if m.role in {"user", "assistant"}]
    recent = recent[-max_history_messages:] if max_history_messages else []
    return [ChatMessage("system", system_prompt), *recent, ChatMessage("user", user_text.strip())]
