import pytest

from mika.core.state import AssistantState, InvalidStateTransition, StateMachine


def test_idle_can_begin_listening_or_thinking() -> None:
    machine = StateMachine()
    assert machine.transition(AssistantState.LISTENING) is AssistantState.LISTENING

    second = StateMachine()
    assert second.transition(AssistantState.THINKING) is AssistantState.THINKING


def test_thinking_can_speak_or_act() -> None:
    speaking = StateMachine(AssistantState.THINKING)
    assert speaking.transition(AssistantState.SPEAKING) is AssistantState.SPEAKING

    acting = StateMachine(AssistantState.THINKING)
    assert acting.transition(AssistantState.ACTING) is AssistantState.ACTING


def test_invalid_transition_is_rejected() -> None:
    machine = StateMachine()
    with pytest.raises(InvalidStateTransition):
        machine.transition(AssistantState.SPEAKING)


def test_emergency_stop_is_terminal() -> None:
    machine = StateMachine()
    assert machine.emergency_stop() is AssistantState.STOPPED
    with pytest.raises(InvalidStateTransition):
        machine.transition(AssistantState.IDLE)
