"""SQLite persistence for demo complaints."""
import os
import sqlite3
from contextlib import closing
from datetime import datetime, timezone

DEFAULT_DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "banksaathi.db")


class ComplaintDB:
    def __init__(self, path: str | None = None):
        self.path = path or os.getenv("BANKSAATHI_DB", DEFAULT_DB)
        with closing(self._connect()) as conn, conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS complaints (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    name TEXT NOT NULL,
                    transaction_id TEXT,
                    description TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'OPEN',
                    created_at TEXT NOT NULL)""")

    def _connect(self):
        conn = sqlite3.connect(self.path, timeout=10)
        conn.row_factory = sqlite3.Row
        return conn

    @staticmethod
    def _to_dict(row):
        item = dict(row)
        item["reference"] = f"CMP{1000 + item.pop('id')}"
        return item

    def add(self, session_id, name, transaction_id, description) -> str:
        with closing(self._connect()) as conn, conn:
            cur = conn.execute(
                "INSERT INTO complaints (session_id, name, transaction_id, description, created_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (session_id, name, transaction_id, description,
                 datetime.now(timezone.utc).isoformat(timespec="seconds")))
            return f"CMP{1000 + cur.lastrowid}"

    def list(self, session_id: str) -> list[dict]:
        """Only this browser session's complaints, so visitors never see each other's data."""
        with closing(self._connect()) as conn:
            rows = conn.execute("SELECT * FROM complaints WHERE session_id = ? ORDER BY id DESC",
                                (session_id,)).fetchall()
        return [self._to_dict(r) for r in rows]

    def find_open(self, session_id: str, transaction_id: str) -> dict | None:
        return next((c for c in self.list(session_id)
                     if c["transaction_id"] == transaction_id and c["status"] == "OPEN"), None)
