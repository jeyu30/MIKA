"""Tests for persistent, user-scoped conversation storage."""
import pytest
from mika.brain.models import ChatMessage
from mika.memory.conversations import ConversationStore

def test_conversation_messages_persist(tmp_path):
    store = ConversationStore(tmp_path / "mika.sqlite3")
    conv = store.create("local", "Test")
    store.add_message("local", conv.id, ChatMessage("user", "Hello"))
    reopened = ConversationStore(tmp_path / "mika.sqlite3")
    assert reopened.messages("local", conv.id) == [ChatMessage("user", "Hello")]

def test_conversation_access_is_user_scoped(tmp_path):
    store = ConversationStore(tmp_path / "mika.sqlite3")
    conv = store.create("alice")
    with pytest.raises(PermissionError):
        store.add_message("bob", conv.id, ChatMessage("user", "No access"))
    with pytest.raises(PermissionError):
        store.messages("bob", conv.id)
    assert store.delete("bob", conv.id) is False
    assert store.get("alice", conv.id) is not None

def test_delete_cascades_messages(tmp_path):
    store = ConversationStore(tmp_path / "mika.sqlite3")
    conv = store.create("local")
    store.add_message("local", conv.id, ChatMessage("user", "Remove me"))
    assert store.delete("local", conv.id)
    assert store.get("local", conv.id) is None
