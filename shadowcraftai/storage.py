"""SQLite storage for chat history and user-added knowledge."""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from typing import Iterable

DB_PATH = Path(os.getenv("SHADOWCRAFTAI_DB", "data/shadowcraftai.db"))
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def connect():
    db = sqlite3.connect(DB_PATH, timeout=15)
    db.row_factory = sqlite3.Row
    return db


def init_db():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('user','assistant')),
            content TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")
        db.execute("CREATE INDEX IF NOT EXISTS idx_messages_session ON messages(session_id, id)")
        db.execute("""CREATE TABLE IF NOT EXISTS knowledge (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")


def get_history(session_id: str, limit: int = 12) -> list[dict]:
    init_db()
    with connect() as db:
        rows = db.execute(
            "SELECT role, content FROM messages WHERE session_id=? ORDER BY id DESC LIMIT ?",
            (session_id, max(1, min(limit, 30))),
        ).fetchall()
    return [dict(row) for row in reversed(rows)]


def add_message(session_id: str, role: str, content: str):
    init_db()
    with connect() as db:
        db.execute(
            "INSERT INTO messages(session_id, role, content) VALUES(?,?,?)",
            (session_id, role, content[:12000]),
        )
        # Keep the latest 40 messages per session.
        db.execute("""DELETE FROM messages WHERE session_id=? AND id NOT IN
            (SELECT id FROM messages WHERE session_id=? ORDER BY id DESC LIMIT 40)""",
            (session_id, session_id))


def clear_history(session_id: str):
    init_db()
    with connect() as db:
        db.execute("DELETE FROM messages WHERE session_id=?", (session_id,))


def add_knowledge(question: str, answer: str):
    init_db()
    question, answer = question.strip(), answer.strip()
    if not question or not answer:
        raise ValueError("Pytanie i odpowiedź nie mogą być puste.")
    with connect() as db:
        db.execute("INSERT INTO knowledge(question, answer) VALUES(?,?)",
                   (question[:1000], answer[:8000]))


def get_knowledge() -> list[tuple[str, str]]:
    init_db()
    with connect() as db:
        rows = db.execute("SELECT question, answer FROM knowledge ORDER BY id DESC").fetchall()
    return [(row["question"], row["answer"]) for row in rows]
