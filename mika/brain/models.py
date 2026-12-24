"""Provider-independent chat data models."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Literal

Role = Literal["system", "user", "assistant"]

@dataclass(frozen=True, slots=True)
class ChatMessage:
    """One validated chat message."""
    role: Role
    content: str

    def __post_init__(self) -> None:
        if self.role not in {"system", "user", "assistant"}:
            raise ValueError("Role must be system, user, or assistant.")
        if not isinstance(self.content, str) or not self.content.strip():
            raise ValueError("Message content must not be empty.")
