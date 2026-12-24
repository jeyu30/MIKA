"""Tests for chat message validation."""
import pytest
from mika.brain.models import ChatMessage

def test_valid_message() -> None:
    assert ChatMessage("assistant", "Hello").content == "Hello"

def test_empty_message_is_rejected() -> None:
    with pytest.raises(ValueError):
        ChatMessage("user", " ")
