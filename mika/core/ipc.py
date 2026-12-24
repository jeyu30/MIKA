"""Minimal typed message channel for future GUI/backend IPC."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from queue import Empty, Queue
from typing import Any
from uuid import uuid4


@dataclass(frozen=True, slots=True)
class Message:
    """A message exchanged between application components."""

    topic: str
    payload: dict[str, Any] = field(default_factory=dict)
    message_id: str = field(default_factory=lambda: str(uuid4()))
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class MessageBus:
    """Thread-safe in-process queue; replaceable by a process transport later."""

    def __init__(self) -> None:
        self._queue: Queue[Message] = Queue()

    def publish(self, message: Message) -> None:
        """Publish a message to the shared queue."""
        if not message.topic.strip():
            raise ValueError("Message topic must not be empty.")
        self._queue.put(message)

    def receive(self, timeout: float | None = None) -> Message:
        """Receive the next message, raising queue.Empty on timeout."""
        try:
            return self._queue.get(timeout=timeout)
        except Empty:
            raise

    def pending_count(self) -> int:
        """Return the approximate number of queued messages."""
        return self._queue.qsize()
