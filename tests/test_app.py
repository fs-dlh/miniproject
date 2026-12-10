"""Tests: each test gets its own empty database in a temporary folder (tmp_path).

The features come from docs/project.md; the starter's items example is only a model.
"""

import html

import pytest
from fastapi.testclient import TestClient

from app.main import create_app

NOHUT = {
    "title": "Nohut yemeği",
    "ingredients": "Nohut\nSoğan\nSalça",
    "steps": "Soğanı kavur.\nNohutu ekle ve pişir.",
    "language": "tr",
}
PANCAKES = {
    "title": "Pancakes",
    "ingredients": "Flour\nMilk\nEggs",
    "steps": "Mix.\nFry.",
    "language": "en",
}
SOUPE = {
    "title": "Soupe à l'oignon",
    "ingredients": "Oignons\nBeurre\nBouillon",
    "steps": "Faire revenir.\nMijoter.",
    "language": "fr",
}


@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(tmp_path / "test.db"))


def save(client, recipe):
    """POST the add form without following the redirect."""
    return client.post("/recipes", data=recipe, follow_redirects=False)


def text(res):
    """The page as a reader sees it: Jinja escapes « ' » as &#39;, so unescape before comparing."""
    return html.unescape(res.text)


# ---- Requirement 1: save a recipe in any language, edit, delete ----

# TST-001 — declared in docs/sprints/*/test-strategy.md
def test_saves_a_turkish_recipe_with_three_ingredients_and_two_steps(client):
    assert save(client, NOHUT).status_code == 303
    page = client.get("/").text
    assert "Nohut yemeği" in page

    detail = client.get("/recipes/1").text
    for ingredient in ("Nohut", "Soğan", "Salça"):
        assert ingredient in detail
    assert "<ol" in detail and detail.count("<li>") >= 2
    assert "Soğanı kavur." in detail and "Nohutu ekle ve pişir." in detail



# TST-002 — declared in docs/sprints/*/test-strategy.md
def test_blank_title_is_refused_with_a_visible_message(client):
    res = save(client, {**NOHUT, "title": "   "})
    assert res.status_code == 400
    assert "Title is required." in res.text
    assert "Nohut" not in client.get("/").text



# TST-003 — declared in docs/sprints/*/test-strategy.md
def test_recipe_needs_one_ingredient_and_one_step(client):
    assert save(client, {**NOHUT, "ingredients": "  \n \n"}).status_code == 400
    assert "At least one ingredient is required." in save(client, {**NOHUT, "ingredients": ""}).text
    assert save(client, {**NOHUT, "steps": "\n\n"}).status_code == 400



# TST-004 — declared in docs/sprints/*/test-strategy.md
def test_edit_shows_the_new_title_and_keeps_the_recipe(client):
    save(client, NOHUT)
    assert "Nohut yemeği" in client.get("/recipes/1/edit").text

    res = client.post(
        "/recipes/1", data={**NOHUT, "title": "Nohut yemeği (annem)"}, follow_redirects=False
    )
    assert res.status_code == 303
    page = client.get("/").text
    assert "Nohut yemeği (annem)" in page and "Salça" not in page



# TST-005 — declared in docs/sprints/*/test-strategy.md
def test_delete_asks_for_confirmation_before_removing(client):
    save(client, NOHUT)
    confirm = client.get("/recipes/1/delete")
    assert confirm.status_code == 200
    assert "Delete this recipe?" in confirm.text
    assert "Nohut yemeği" in client.get("/").text

    assert client.post("/recipes/1/delete", follow_redirects=False).status_code == 303
    assert "Nohut yemeği" not in client.get("/").text



# TST-006 — declared in docs/sprints/*/test-strategy.md
def test_unknown_recipe_answers_404(client):
    assert client.get("/recipes/999").status_code == 404


# ---- Requirement 2: find, read and use a recipe ----

# TST-007 — declared in docs/sprints/*/test-strategy.md
def test_search_is_case_insensitive_over_the_title(client):
    save(client, NOHUT)
    save(client, PANCAKES)
    page = client.get("/?q=nohut").text
    assert "Nohut yemeği" in page and "Pancakes" not in page
    assert "Pancakes" in client.get("/?q=PANC").text



# TST-008 — declared in docs/sprints/*/test-strategy.md
def test_search_matches_ingredients_and_works_across_languages(client):
    save(client, NOHUT)
    save(client, PANCAKES)
    save(client, SOUPE)
    assert "Nohut yemeği" in client.get("/?q=soğan").text
    assert "Pancakes" in client.get("/?q=flour").text
    assert "Soupe à l'oignon" in text(client.get("/?q=oignons"))



# TST-009 — declared in docs/sprints/*/test-strategy.md
def test_search_without_match_says_so(client):
    save(client, NOHUT)
    assert "No recipe matches this search." in client.get("/?q=pizza").text



# TST-010 — declared in docs/sprints/*/test-strategy.md
def test_pages_are_phone_first(client):
    assert 'name="viewport"' in client.get("/").text
    css = client.get("/static/style.css").text
    assert "min-height: 44px" in css
    assert "max-width" in css
    # a button label stays on one line: min-width: 44px would otherwise let the flex row shrink a
    # « Rechercher » button below its text and split the word over two rows
    assert "white-space: nowrap" in css


# ---- Requirement 3: the same box from any device ----

# TST-011 — declared in docs/sprints/*/test-strategy.md
def test_two_devices_share_one_database(tmp_path):
    path = tmp_path / "shared.db"
    phone = TestClient(create_app(path))
    laptop = TestClient(create_app(path))

    save(phone, NOHUT)
    assert "Nohut yemeği" in laptop.get("/").text

    laptop.post("/recipes/1/delete", follow_redirects=False)
    assert "Nohut yemeği" not in phone.get("/").text



# TST-012 — declared in docs/sprints/*/test-strategy.md
def test_recipes_survive_a_restart(tmp_path):
    path = tmp_path / "restart.db"
    save(TestClient(create_app(path)), NOHUT)
    assert "Nohut yemeği" in TestClient(create_app(path)).get("/").text


# ---- Requirement 4: the UI in her languages ----

# TST-013 — declared in docs/sprints/*/test-strategy.md
def test_switching_to_french_changes_the_labels(client):
    client.get("/lang/fr", follow_redirects=False)
    page = client.get("/").text
    assert "Recettes" in page and "Ajouter" in page and "Rechercher" in page



# TST-014 — declared in docs/sprints/*/test-strategy.md
def test_switching_to_turkish_changes_the_labels(client):
    client.get("/lang/tr", follow_redirects=False)
    page = client.get("/").text
    assert "Tarifler" in page and "Ekle" in page and "Ara" in page



# TST-015 — declared in docs/sprints/*/test-strategy.md
def test_recipe_text_is_stored_and_shown_as_written(client):
    save(client, SOUPE)
    client.get("/lang/tr", follow_redirects=False)
    page = text(client.get("/recipes/1"))
    assert "Soupe à l'oignon" in page
    assert "Faire revenir." in page



# TST-016 — declared in docs/sprints/*/test-strategy.md
def test_unknown_ui_language_answers_404(client):
    assert client.get("/lang/de", follow_redirects=False).status_code == 404



# TST-023 — declared in docs/sprints/*/test-strategy.md
def test_TST_023_search_folds_turkish_capitals(client):
    """TST-023 — REQ-002 c1 / RVW-002: 'İ' folds to 'i' + a combining dot; 'içli' must still match."""
    save(client, {"title": "İçli köfte", "ingredients": "Bulgur\nKıyma", "steps": "Yoğur.", "language": "tr"})
    save(client, NOHUT)

    assert "İçli köfte" in text(client.get("/?q=içli"))
    assert "İçli köfte" in text(client.get("/?q=İÇLİ"))
    assert "Nohut yemeği" in text(client.get("/?q=YEMEĞİ"))
