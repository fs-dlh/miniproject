"""Data-layer tests: the search index (TST-024)."""

from app import db


def test_TST_024_init_repairs_rows_written_with_the_old_fold(tmp_path):
    """TST-024 — RVW-002: a row stored with 'i̇çli' becomes findable once init() reindexes."""
    path = tmp_path / "old.db"
    db.init(path)
    with db.connect(path) as conn:
        conn.execute(
            "INSERT INTO recipes (title, ingredients, steps, language, search_text)"
            " VALUES (?, ?, ?, ?, ?)",
            # the old folding rule: 'İ'.casefold() == 'i' + U+0307 COMBINING DOT ABOVE
            ("İçli köfte", "Bulgur", "Yoğur.", "tr", "i\u0307çli köfte bulgur"),
        )
    assert db.list_recipes(path, "içli") == []

    db.init(path)  # the next app start repairs the index

    assert [r["title"] for r in db.list_recipes(path, "içli")] == ["İçli köfte"]
