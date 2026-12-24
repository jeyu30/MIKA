"""Headless-safe checks for GUI module import and chat state helpers."""
from mika.gui.window import MikaWindow
from mika.brain.models import ChatMessage

def test_gui_module_imports_without_creating_a_window():
    assert MikaWindow is not None

def test_chat_message_history_model_is_valid():
    history = [ChatMessage("user", "Hi"), ChatMessage("assistant", "Hello")]
    assert [item.role for item in history] == ["user", "assistant"]
