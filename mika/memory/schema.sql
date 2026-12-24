PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS memory_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    category TEXT NOT NULL,
    content TEXT NOT NULL,
    source TEXT NOT NULL DEFAULT 'user',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, category, content)
);

CREATE INDEX IF NOT EXISTS idx_memory_user_category
    ON memory_records(user_id, category);
CREATE INDEX IF NOT EXISTS idx_memory_user_updated
    ON memory_records(user_id, updated_at);
