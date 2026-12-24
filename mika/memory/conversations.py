"""Persistent local conversation history with explicit user scoping."""
from __future__ import annotations
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from mika.brain.models import ChatMessage

@dataclass(frozen=True, slots=True)
class Conversation:
    id: int
    user_id: str
    title: str
    created_at: str
    updated_at: str

class ConversationStore:
    """Persist conversations and messages in SQLite, scoped by local user ID."""
    def __init__(self, database_path: str | Path) -> None:
        self._path = Path(database_path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE INDEX IF NOT EXISTS idx_conversations_user
                    ON conversations(user_id, updated_at);
                CREATE TABLE IF NOT EXISTS conversation_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id INTEGER NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
                    role TEXT NOT NULL CHECK(role IN ('user','assistant')),
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE INDEX IF NOT EXISTS idx_messages_conversation
                    ON conversation_messages(conversation_id, id);
            """)

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self._path, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        return db

    @staticmethod
    def _validate_user(user_id: str) -> None:
        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("A non-empty user_id is required.")

    def create(self, user_id: str, title: str = "New conversation") -> Conversation:
        self._validate_user(user_id)
        if not title.strip():
            title = "New conversation"
        with self._connect() as db:
            cur = db.execute(
                "INSERT INTO conversations(user_id,title) VALUES (?,?)",
                (user_id, title[:120]),
            )
            row = db.execute("SELECT * FROM conversations WHERE id=?", (cur.lastrowid,)).fetchone()
        return self._conversation(row)

    def get(self, user_id: str, conversation_id: int) -> Conversation | None:
        self._validate_user(user_id)
        with self._connect() as db:
            row = db.execute(
                "SELECT * FROM conversations WHERE id=? AND user_id=?",
                (conversation_id, user_id),
            ).fetchone()
        return self._conversation(row) if row else None

    def add_message(self, user_id: str, conversation_id: int, message: ChatMessage) -> None:
        self._validate_user(user_id)
        with self._connect() as db:
            owned = db.execute(
                "SELECT id FROM conversations WHERE id=? AND user_id=?",
                (conversation_id, user_id),
            ).fetchone()
            if owned is None:
                raise PermissionError("Conversation does not belong to this user.")
            db.execute(
                "INSERT INTO conversation_messages(conversation_id,role,content) VALUES (?,?,?)",
                (conversation_id, message.role, message.content),
            )
            db.execute(
                "UPDATE conversations SET updated_at=CURRENT_TIMESTAMP WHERE id=?",
                (conversation_id,),
            )

    def messages(self, user_id: str, conversation_id: int) -> list[ChatMessage]:
        if self.get(user_id, conversation_id) is None:
            raise PermissionError("Conversation does not belong to this user.")
        with self._connect() as db:
            rows = db.execute(
                "SELECT role,content FROM conversation_messages WHERE conversation_id=? ORDER BY id",
                (conversation_id,),
            ).fetchall()
        return [ChatMessage(row["role"], row["content"]) for row in rows]

    def delete(self, user_id: str, conversation_id: int) -> bool:
        self._validate_user(user_id)
        with self._connect() as db:
            cur = db.execute(
                "DELETE FROM conversations WHERE id=? AND user_id=?",
                (conversation_id, user_id),
            )
        return cur.rowcount == 1

    @staticmethod
    def _conversation(row: sqlite3.Row) -> Conversation:
        return Conversation(row["id"], row["user_id"], row["title"],
                            row["created_at"], row["updated_at"])
