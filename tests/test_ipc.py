from mika.core.ipc import Message, MessageBus


def test_message_bus_publishes_and_receives() -> None:
    bus = MessageBus()
    message = Message(topic="assistant.status", payload={"state": "idle"})
    bus.publish(message)

    assert bus.pending_count() == 1
    assert bus.receive(timeout=0.1) == message
    assert bus.pending_count() == 0
