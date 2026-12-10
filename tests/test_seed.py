"""Tests for the demo seed (REQ-005) — each test gets its own empty database in tmp_path."""

from pathlib import Path

from fastapi.testclient import TestClient

from app import db, settings
from app.main import create_app
from seed import DEMO_RECIPES, main as seed_main, seed


def test_TST_017_seed_fills_an_empty_database_with_the_three_recipes(tmp_path):
    """TST-017 — REQ-005 criterion 1: an empty course database gets the three sample recipes."""
    path = tmp_path / "empty.db"
    db.init(path)

    assert seed(path) == 3

    recipes = db.list_recipes(path)
    assert len(recipes) == 3
    assert {(r["title"], r["language"]) for r in recipes} == {
        ("Pancakes", "en"),
        ("Soupe à l'oignon", "fr"),
        ("Mercimek çorbası", "tr"),
    }
    # the recipes are usable, not just rows: they show up on the page
    assert "Mercimek çorbası" in TestClient(create_app(path)).get("/").text


def test_TST_018_seeding_twice_adds_nothing_the_second_time(tmp_path):
    """TST-018 — REQ-005 criterion 2: the seed is idempotent."""
    path = tmp_path / "twice.db"
    db.init(path)

    assert seed(path) == 3
    assert seed(path) == 0
    assert len(db.list_recipes(path)) == 3


def test_TST_019_seed_leaves_a_database_with_recipes_alone(tmp_path):
    """TST-019 — DEC-004: a non-empty table is never seeded, so a deleted demo recipe stays deleted."""
    path = tmp_path / "home.db"
    db.init(path)
    db.add_recipe(path, "Annemin nohutu", "Nohut\nSoğan", "Pişir.", "tr")

    assert seed(path) == 0

    recipes = db.list_recipes(path)
    assert [r["title"] for r in recipes] == ["Annemin nohutu"]
    assert not any(r["title"] in {d["title"] for d in DEMO_RECIPES} for r in recipes)


def test_TST_021_the_course_and_home_instances_resolve_different_files(monkeypatch, tmp_path):
    """TST-021 — REQ-005 c3: the database path comes from DATA_DIR/DB_FILE, never from a constant."""
    monkeypatch.setenv("DATA_DIR", "/data")
    monkeypatch.setenv("DB_FILE", "recipebox.db")
    assert settings.db_path() == Path("/data/recipebox.db")

    monkeypatch.setenv("DATA_DIR", str(tmp_path / "home"))
    monkeypatch.setenv("DB_FILE", "app.db")
    assert settings.db_path() == tmp_path / "home" / "app.db"

    monkeypatch.delenv("DATA_DIR")
    monkeypatch.delenv("DB_FILE")
    assert settings.db_path() == Path("./data/app.db")


def test_TST_022_the_seed_command_writes_to_the_configured_database(monkeypatch, tmp_path, capsys):
    """TST-022 — REQ-005 c1: `python -m seed` seeds $DATA_DIR and re-runs as a no-op."""
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    monkeypatch.setenv("DB_FILE", "recipebox.db")

    seed_main()
    assert "Seeded 3 demo recipes" in capsys.readouterr().out
    db_path = tmp_path / "recipebox.db"
    assert len(db.list_recipes(db_path)) == 3

    seed_main()
    assert "Nothing to do" in capsys.readouterr().out
    assert len(db.list_recipes(db_path)) == 3
