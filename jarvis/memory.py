'''Small local SQLite memory store.'''
import sqlite3
from pathlib import Path
from typing import List, Tuple

class MemoryStore:
    def __init__(self, database_path: str):
        self.database_path = database_path
        Path(database_path).parent.mkdir(parents=True, exist_ok=True) if str(Path(database_path).parent) not in ("", ".") else None
        self._initialize()

    def _connect(self):
        return sqlite3.connect(self.database_path)

    def _initialize(self):
        with self._connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def remember(self, content: str) -> int:
        content = content.strip()
        if not content:
            raise ValueError("La mémoire ne peut pas être vide.")
        with self._connect() as connection:
            cursor = connection.execute("INSERT INTO memories(content) VALUES (?)", (content,))
            return int(cursor.lastrowid)

    def recent(self, limit: int = 20) -> List[Tuple[int, str, str]]:
        if not 1 &lt;= limit &lt;= 100:
            raise ValueError("La limite doit être comprise entre 1 et 100.")
        with self._connect() as connection:
            return connection.execute(
                "SELECT id, content, created_at FROM memories ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()

    def forget(self, memory_id: int) -> bool:
        with self._connect() as connection:
            cursor = connection.execute("DELETE FROM memories WHERE id = ?", (memory_id,))
            return cursor.rowcount &gt; 0
