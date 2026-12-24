"""Tests for the assistant agent."""
from mika.brain.agent import AssistantAgent
from mika.brain.models import ChatMessage

class FakeLLM:
    def __init__(self) -> None:
        self.messages = []

    def chat(self, messages: list[ChatMessage]) -> str:
        self.messages = messages
        return "Hello from MIKA."

def test_agent_builds_context_and_returns_response() -> None:
    llm = FakeLLM()
    agent = AssistantAgent(llm, system_prompt="Test persona")
    assert agent.respond("Hi", [ChatMessage("user", "Earlier")]) == "Hello from MIKA."
    assert [m.role for m in llm.messages] == ["system", "user", "user"]
    assert llm.messages[0].content == "Test persona"
