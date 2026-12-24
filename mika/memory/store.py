"""SQLite memory storage with explicit user scoping."""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

MemoryCategory = Literal["preference", "project", "fact", "instruction"]

@dataclass(frozen=True, slots=True)
class MemoryRecord:
    """A stored memory record."""
    id: int
    user_id: str
    category: str
    content: str
    source: str
    created_at: str
    updated_at: str

class MemoryStore:
    """Store and retrieve explicit memories, isolated by user_id."""
    def __init__(self, database_path: str | Path) -> None:
        self._path = Path(database_path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        schema_path = Path(__file__).with_name("schema.sql")
        schema = schema_path.read_text(encoding="utf-8")
        with self._connect() as connection:
            connection.executescript(schema)

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self._path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    @staticmethod
    def _validate_scope(user_id: str) -> None:
        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("A non-empty user_id is required.")

    def add(self, user_id: str, category: MemoryCategory, content: str,
            *, source: str = "user") -> MemoryRecord:
        """Add or return an identical memory for the same user."""
        self._validate_scope(user_id)
        if category not in {"preference", "project", "fact", "instruction"}:
            raise ValueError("Unsupported memory category.")
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Memory content must not be empty.")
        if not isinstance(source, str) or not source.strip():
            raise ValueError("Memory source must not be empty.")
        with self._connect() as connection:
            connection.execute(
                """INSERT INTO memory_records(user_id, category, content, source)
                   VALUES (?, ?, ?, ?)
                   ON CONFLICT(user_id, category, content) DO NOTHING""",
                (user_id, category, content.strip(), source.strip()),
            )
            row = connection.execute(
                """SELECT * FROM memory_records
                   WHERE user_id=? AND category=? AND content=?""",
                (user_id, category, content.strip()),
            ).fetchone()
        return self._record(row)

    def search(self, user_id: str, query: str, *, limit: int = 10) -> list[MemoryRecord]:
        """Find matching memories belonging only to the requested user."""
        self._validate_scope(user_id)
        if not isinstance(query, str) or not query.strip():
            raise ValueError("Search query must not be empty.")
        if not 1 <= limit <= 100:
            raise ValueError("limit must be between 1 and 100.")
        needle = f"%{query.strip()}%"
        with self._connect() as connection:
            rows = connection.execute(
                """SELECT * FROM memory_records
                   WHERE user_id=? AND (content LIKE ? OR category LIKE ?)
                   ORDER BY updated_at DESC, id DESC LIMIT ?""",
                (user_id, needle, needle, limit),
            ).fetchall()
        return [self._record(row) for row in rows]

    def list_all(self, user_id: str, *, limit: int = 100) -> list[MemoryRecord]:
        """List only the requested user's memories."""
        self._validate_scope(user_id)
        if not 1 <= limit <= 500:
            raise ValueError("limit must be between 1 and 500.")
        with self._connect() as connection:
            rows = connection.execute(
                """SELECT * FROM memory_records WHERE user_id=?
                   ORDER BY updated_at DESC, id DESC LIMIT ?""",
                (user_id, limit),
            ).fetchall()
        return [self._record(row) for row in rows]

    def delete(self, user_id: str, memory_id: int) -> bool:
        """Delete one memory only when it belongs to the specified user."""
        self._validate_scope(user_id)
        if memory_id <= 0:
            raise ValueError("memory_id must be positive.")
        with self._connect() as connection:
            cursor = connection.execute(
                "DELETE FROM memory_records WHERE id=? AND user_id=?",
                (memory_id, user_id),
            )
        return cursor.rowcount == 1

    @staticmethod
    def _record(row: sqlite3.Row) -> MemoryRecord:
        return MemoryRecord(
            id=row["id"], user_id=row["user_id"], category=row["category"],
            content=row["content"], source=row["source"],
            created_at=row["created_at"], updated_at=row["updated_at"],
        )
