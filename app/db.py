"""The database: one SQLite file (sqlite3 is part of Python, nothing to install).

Add a table: one more CREATE TABLE IF NOT EXISTS in SCHEMA, plus its functions below (see STACK.md).
"""

import sqlite3
import unicodedata
from pathlib import Path

from app import settings
from app.text import fold, lines  # re-exported: existing callers keep using db.fold / db.lines

SCHEMA = """
CREATE TABLE IF NOT EXISTS recipes (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT NOT NULL,
    ingredients TEXT NOT NULL,
    steps       TEXT NOT NULL,
    language    TEXT NOT NULL,
    search_text TEXT NOT NULL,
    created_at  TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
"""

# One row per recipe: ingredients and steps are one item per line, as typed on the form.
COLUMNS = "id, title, ingredients, steps, language, created_at, updated_at"


def connect(path: Path) -> sqlite3.Connection:
    """One short connection per operation: safe with FastAPI's threads."""
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init(path: Path) -> None:
    with connect(path) as conn:
        conn.executescript(SCHEMA)
    reindex(path)


def search_text(title: str, ingredients: str) -> str:
    """Title + ingredients, folded once at write time so search ignores case and accents."""
    return fold(" ".join([title, *lines(ingredients)]))


def reindex(path: Path) -> int:
    """Recompute `search_text` for rows written before a folding change; returns rows repaired."""
    repaired = 0
    with connect(path) as conn:
        for row in conn.execute("SELECT id, title, ingredients, search_text FROM recipes"):
            wanted = search_text(row["title"], row["ingredients"])
            if row["search_text"] != wanted:
                conn.execute("UPDATE recipes SET search_text = ? WHERE id = ?", (wanted, row["id"]))
                repaired += 1
    return repaired


def ingredients_index(path: Path, terms: list[str], limit: int) -> list[dict]:
    """Rows that mention at least one term, title + ingredients only, newest first (DES-011).

    Two bounds, both load-bearing: the SQL prefilter means a specific selection materialises only the recipes
    that could match, and `limit` is a read budget, deliberately **not** `max_recipes()` (the write ceiling).
    Reading `list_recipes()` here would pull every step too: at the cap that is ~83 MB per request, and
    re-normalising it per request is what RVW-102 measured.
    """
    wanted = [t for t in dict.fromkeys(terms) if t]
    if not wanted:
        return []
    where = " OR ".join(["instr(search_text, ?) > 0"] * len(wanted))
    with connect(path) as conn:
        rows = conn.execute(
            f"SELECT id, title, ingredients, language FROM recipes WHERE {where}"
            " ORDER BY id DESC LIMIT ?", (*wanted, limit)
        ).fetchall()
    return [dict(r) for r in rows]


def add_recipe_within_cap(path: Path, cap: int, title: str, ingredients: str, steps: str,
                          language: str) -> dict | None:
    """Insert only if the store is below `cap`, in ONE statement — no count-then-insert race (RVW-111)."""
    with connect(path) as conn:
        row = conn.execute(
            "INSERT INTO recipes (title, ingredients, steps, language, search_text)"
            " SELECT ?, ?, ?, ?, ? WHERE (SELECT COUNT(*) FROM recipes) < ?"
            " RETURNING " + COLUMNS,
            (title, ingredients, steps, language, search_text(title, ingredients), cap),
        ).fetchone()
    return dict(row) if row else None


def has_recipes(path: Path) -> bool:
    """Whether the box holds anything at all — the empty state must not be inferred from a filtered read."""
    with connect(path) as conn:
        return conn.execute("SELECT 1 FROM recipes LIMIT 1").fetchone() is not None


def list_recipes(path: Path, query: str = "") -> list[dict]:
    """Newest first; with a query, only the recipes whose title or ingredients contain it."""
    term = fold(query.strip())
    with connect(path) as conn:
        if term:
            rows = conn.execute(
                f"SELECT {COLUMNS} FROM recipes WHERE instr(search_text, ?) > 0 ORDER BY id DESC",
                (term,),
            ).fetchall()
        else:
            rows = conn.execute(f"SELECT {COLUMNS} FROM recipes ORDER BY id DESC").fetchall()
    return [dict(r) for r in rows]


def get_recipe(path: Path, recipe_id: int) -> dict | None:
    with connect(path) as conn:
        row = conn.execute(f"SELECT {COLUMNS} FROM recipes WHERE id = ?", (recipe_id,)).fetchone()
    return dict(row) if row else None


def count_recipes(path: Path) -> int:
    """How many rows exist — the number the write path bounds (RVW-077)."""
    with connect(path) as conn:
        return conn.execute("SELECT COUNT(*) FROM recipes").fetchone()[0]


def add_recipe(path: Path, title: str, ingredients: str, steps: str, language: str) -> dict:
    with connect(path) as conn:
        row = conn.execute(
            "INSERT INTO recipes (title, ingredients, steps, language, search_text)"
            " VALUES (?, ?, ?, ?, ?) RETURNING " + COLUMNS,
            (title, ingredients, steps, language, search_text(title, ingredients)),
        ).fetchone()
    return dict(row)


def update_recipe(
    path: Path, recipe_id: int, title: str, ingredients: str, steps: str, language: str
) -> dict | None:
    with connect(path) as conn:
        row = conn.execute(
            "UPDATE recipes SET title = ?, ingredients = ?, steps = ?, language = ?,"
            " search_text = ?, updated_at = datetime('now') WHERE id = ? RETURNING " + COLUMNS,
            (title, ingredients, steps, language, search_text(title, ingredients), recipe_id),
        ).fetchone()
    return dict(row) if row else None


def delete_recipe(path: Path, recipe_id: int) -> bool:
    with connect(path) as conn:
        return conn.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,)).rowcount > 0


def add_recipes(path: Path, recipes: list[dict], only_if_empty: bool = False) -> int:
    """Insert several recipes in ONE transaction — all or nothing (RVW-005).

    With `only_if_empty`, the emptiness check and the inserts share one write transaction, so two
    concurrent runs cannot both see an empty table and insert twice.
    """
    if not recipes:
        return 0
    values = [
        (
            r["title"],
            r["ingredients"],
            r["steps"],
            r["language"],
            search_text(r["title"], r["ingredients"]),
        )
        for r in recipes
    ]
    conn = connect(path)
    conn.isolation_level = None  # explicit transaction control below
    try:
        conn.execute("BEGIN IMMEDIATE")  # take the write lock before the check
        if only_if_empty and conn.execute("SELECT 1 FROM recipes LIMIT 1").fetchone():
            conn.execute("ROLLBACK")
            return 0
        conn.executemany(
            "INSERT INTO recipes (title, ingredients, steps, language, search_text)"
            " VALUES (?, ?, ?, ?, ?)",
            values,
        )
        conn.execute("COMMIT")
        return len(values)
    except BaseException:
        conn.execute("ROLLBACK")
        raise
    finally:
        conn.close()
