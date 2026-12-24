"""Explicit state model and transition validation for MIKA."""

from __future__ import annotations

from enum import Enum


class AssistantState(str, Enum):
    IDLE = "idle"
    LISTENING = "listening"
    THINKING = "thinking"
    SPEAKING = "speaking"
    ACTING = "acting"
    STOPPED = "stopped"


_ALLOWED_TRANSITIONS: dict[AssistantState, frozenset[AssistantState]] = {
    AssistantState.IDLE: frozenset(
        {AssistantState.LISTENING, AssistantState.THINKING, AssistantState.STOPPED}
    ),
    AssistantState.LISTENING: frozenset(
        {AssistantState.IDLE, AssistantState.THINKING, AssistantState.STOPPED}
    ),
    AssistantState.THINKING: frozenset(
        {AssistantState.IDLE, AssistantState.SPEAKING, AssistantState.ACTING, AssistantState.STOPPED}
    ),
    AssistantState.SPEAKING: frozenset(
        {AssistantState.IDLE, AssistantState.LISTENING, AssistantState.STOPPED}
    ),
    AssistantState.ACTING: frozenset(
        {AssistantState.IDLE, AssistantState.THINKING, AssistantState.STOPPED}
    ),
    AssistantState.STOPPED: frozenset(),
}


class InvalidStateTransition(RuntimeError):
    """Raised when an invalid assistant state transition is requested."""


class StateMachine:
    """Small synchronous state machine suitable for GUI/backend coordination."""

    def __init__(self, initial: AssistantState = AssistantState.IDLE) -> None:
        self._state = initial

    @property
    def state(self) -> AssistantState:
        """Return the current assistant state."""
        return self._state

    def transition(self, target: AssistantState) -> AssistantState:
        """Move to target if the transition is explicitly allowed."""
        if target not in _ALLOWED_TRANSITIONS[self._state]:
            raise InvalidStateTransition(
                f"Transition from '{self._state.value}' to '{target.value}' is not allowed."
            )
        self._state = target
        return self._state

    def emergency_stop(self) -> AssistantState:
        """Enter the terminal stopped state."""
        if self._state is not AssistantState.STOPPED:
            self._state = AssistantState.STOPPED
        return self._state
