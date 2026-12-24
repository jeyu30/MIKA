"""Tests for relevance ranking."""
from mika.memory.retrieval import retrieve_relevant
from mika.memory.store import MemoryRecord

def record(identifier, content):
    return MemoryRecord(identifier, "alice", "fact", content, "user", "now", "now")

def test_retrieval_ranks_token_overlap():
    items = [record(1, "Python basics"), record(2, "Python desktop automation tools")]
    result = retrieve_relevant(items, "Python desktop automation")
    assert [item.id for item in result] == [2, 1]

def test_retrieval_ignores_nonmatching_records():
    assert retrieve_relevant([record(1, "Gardening")], "database") == []
