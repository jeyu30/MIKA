"""Tests for persistent, user-isolated memory."""
from mika.memory.store import MemoryStore

def test_memory_persists_between_store_instances(tmp_path):
    db = tmp_path / "memory.sqlite3"
    first = MemoryStore(db)
    first.add("alice", "preference", "Prefers concise answers")
    second = MemoryStore(db)
    assert second.search("alice", "concise")[0].content == "Prefers concise answers"

def test_users_cannot_search_or_delete_each_others_memory(tmp_path):
    store = MemoryStore(tmp_path / "memory.sqlite3")
    record = store.add("alice", "fact", "Private project detail")
    assert store.search("bob", "Private") == []
    assert store.delete("bob", record.id) is False
    assert len(store.list_all("alice")) == 1

def test_duplicate_memory_is_not_duplicated(tmp_path):
    store = MemoryStore(tmp_path / "memory.sqlite3")
    one = store.add("alice", "fact", "Same fact")
    two = store.add("alice", "fact", "Same fact")
    assert one.id == two.id
    assert len(store.list_all("alice")) == 1

def test_delete_is_scoped_to_user(tmp_path):
    store = MemoryStore(tmp_path / "memory.sqlite3")
    record = store.add("alice", "fact", "Removable")
    assert store.delete("alice", record.id) is True
    assert store.list_all("alice") == []
