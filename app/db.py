"""The database: one SQLite file (sqlite3 is part of Python, nothing to install).

Add a table: one more CREATE TABLE IF NOT EXISTS in SCHEMA, plus its functions below (see STACK.md).
"""

import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS items (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    title      TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


def connect(path: Path) -> sqlite3.Connection:
    """One short connection per operation: safe with FastAPI's threads."""
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init(path: Path) -> None:
    with connect(path) as conn:
        conn.executescript(SCHEMA)


def list_items(path: Path) -> list[dict]:
    with connect(path) as conn:
        rows = conn.execute("SELECT id, title, created_at FROM items ORDER BY id").fetchall()
    return [dict(r) for r in rows]


def add_item(path: Path, title: str) -> dict:
    with connect(path) as conn:
        row = conn.execute(
            "INSERT INTO items (title) VALUES (?) RETURNING id, title, created_at", (title,)
        ).fetchone()
    return dict(row)
