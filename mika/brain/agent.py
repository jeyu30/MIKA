"""Conversation agent combining persona, context, and an LLM client."""
from __future__ import annotations
from collections.abc import Sequence
from mika.brain.context import build_messages
from mika.brain.models import ChatMessage
from mika.brain.persona import SYSTEM_PROMPT
from mika.brain.provider import LLMClient

class AssistantAgent:
    """Generate text responses without executing tools or desktop actions."""
    def __init__(self, llm: LLMClient, *, system_prompt: str = SYSTEM_PROMPT,
                 max_history_messages: int = 20) -> None:
        if max_history_messages < 0:
            raise ValueError("max_history_messages must not be negative.")
        self._llm = llm
        self._system_prompt = system_prompt
        self._max_history_messages = max_history_messages

    def respond(self, user_text: str, history: Sequence[ChatMessage] = ()) -> str:
        """Generate one assistant response from supplied conversation history."""
        messages = build_messages(self._system_prompt, history, user_text,
                                  max_history_messages=self._max_history_messages)
        return self._llm.chat(messages)
