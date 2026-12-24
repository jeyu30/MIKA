"""Simple relevance retrieval for user-scoped memories."""
from __future__ import annotations
import re
from collections.abc import Sequence
from mika.memory.store import MemoryRecord

_WORDS = re.compile(r"[a-zA-Z0-9_]+")

def retrieve_relevant(records: Sequence[MemoryRecord], query: str,
                      *, limit: int = 5) -> list[MemoryRecord]:
    """Rank supplied records by token overlap; never fetch or execute instructions."""
    if limit < 1:
        raise ValueError("limit must be positive.")
    terms = {word.casefold() for word in _WORDS.findall(query)}
    if not terms:
        return []
    scored: list[tuple[int, int, MemoryRecord]] = []
    for record in records:
        words = {word.casefold() for word in _WORDS.findall(record.content)}
        score = len(terms & words)
        if score:
            scored.append((score, record.id, record))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [item[2] for item in scored[:limit]]
