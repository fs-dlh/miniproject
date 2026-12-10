"""Tests for the demo seed (REQ-005) — each test gets its own empty database in tmp_path."""

import sqlite3
from pathlib import Path

import pytest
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
    # the recipes are usable, not just rows: their content renders on the page (RVW-011)
    client = TestClient(create_app(path))
    assert "Mercimek çorbası" in client.get("/").text
    for recipe in recipes:
        detail = client.get(f"/recipes/{recipe['id']}").text
        assert db.lines(recipe["ingredients"])[0] in detail
        assert db.lines(recipe["steps"])[0] in detail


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


def test_TST_035_a_half_emptied_demo_is_not_restored(tmp_path):
    """TST-035 — REQ-005 / DEC-004: the boundary the rationale names — 2 of 3 demo recipes left.

    A re-run must add nothing, so a visitor who deletes one sample cannot be surprised by its return.
    """
    path = tmp_path / "partial.db"
    db.init(path)
    seed(path)
    survivor = db.list_recipes(path)[0]
    db.delete_recipe(path, survivor["id"])

    assert seed(path) == 0
    assert db.count_recipes(path) == 2
    assert survivor["title"] not in [r["title"] for r in db.list_recipes(path)]


def test_TST_035_a_fully_emptied_box_is_reseeded(tmp_path):
    """TST-035 — DEC-004 amendment (RVW-092): the guard is *table empty*, so 0 of 3 re-seeds.

    This is the case the deployment now relies on and the one a home user would find wrong — which is
    why the home instance never seeds implicitly and the course instance may.
    """
    path = tmp_path / "empty.db"
    db.init(path)
    seed(path)
    for recipe in db.list_recipes(path):
        db.delete_recipe(path, recipe["id"])
    assert db.count_recipes(path) == 0

    assert seed(path) == 3
    assert db.count_recipes(path) == 3


def test_TST_036_an_invalid_demo_fixture_fails_loudly(monkeypatch, tmp_path):
    """TST-036 — RVW-017: the seed validates its fixtures, so a bad one cannot enter the table."""
    import seed as seed_module

    monkeypatch.setattr(
        seed_module, "DEMO_RECIPES", [{"title": "  ", "ingredients": "x", "steps": "y", "language": "tr"}]
    )
    path = tmp_path / "bad.db"
    db.init(path)

    with pytest.raises(SystemExit) as exit_info:
        seed_module.seed(path)

    assert "title_required" in str(exit_info.value)
    assert db.count_recipes(path) == 0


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

    assert seed_main() == 0
    assert "Seeded 3 demo recipes" in capsys.readouterr().out
    db_path = tmp_path / "recipebox.db"
    assert len(db.list_recipes(db_path)) == 3

    assert seed_main() == 0
    assert "Nothing to do" in capsys.readouterr().out
    assert len(db.list_recipes(db_path)) == 3


def test_TST_025_the_seed_refuses_the_home_database_by_default(monkeypatch, capsys, tmp_path):
    """TST-025 — RVW-006: with DATA_DIR unset the command refuses instead of writing into ./data."""
    monkeypatch.delenv("DATA_DIR", raising=False)
    monkeypatch.delenv("DB_FILE", raising=False)
    monkeypatch.chdir(tmp_path)  # the default ./data would be created here if the guard failed

    assert seed_main() == 2

    assert "Refusing to seed" in capsys.readouterr().out
    assert not (tmp_path / "data" / "app.db").exists()


def test_TST_026_one_bad_row_rolls_back_the_whole_seed(tmp_path):
    """TST-026 — RVW-005: a failed insert leaves the table empty, so a re-run can still complete."""
    path = tmp_path / "atomic.db"
    db.init(path)
    good = {"title": "A", "ingredients": "x", "steps": "y", "language": "tr"}
    bad = {"title": "B", "ingredients": "y", "steps": "y", "language": None}  # NOT NULL, mid-transaction

    with pytest.raises(sqlite3.IntegrityError):
        db.add_recipes(path, [good, bad])

    assert db.count_recipes(path) == 0
