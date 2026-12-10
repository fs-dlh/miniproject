"""TST-040 — a cross-site page cannot delete or add recipes on the public instance.

RVW-087: `POST /recipes` and `POST /recipes/{id}/delete` accepted any form submission from any origin.
The demo is public and unauthenticated by decision, so a third-party page could wipe the box — and because
`/data` is now persistent and `seed.py` refills only a completely empty table, a partial deletion is
permanent and breaks the only acceptance check for REQ-103 (the sample titles disappear).

The rule: reject a **state-changing** request whose `Origin` (or `Referer`) names a different host.
Requests with neither header are allowed — the deploy check and `curl` send none, and browsers have sent
`Origin` on cross-site POSTs since 2010, so the guard covers what a browser can actually do.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import create_app

RECIPE = {"title": "Pancakes", "ingredients": "Flour\nMilk", "steps": "Mix.", "language": "en"}
EVIL = {"origin": "https://evil.example"}
SAME = {"origin": "http://testserver"}


@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(tmp_path / "origin.db"))


def test_TST_040_a_cross_site_post_cannot_create_a_recipe(client):
    res = client.post("/recipes", data=RECIPE, headers=EVIL, follow_redirects=False)
    assert res.status_code == 403, f"a cross-site create answered {res.status_code}, not 403"
    assert "Pancakes" not in client.get("/").text


def test_TST_040_a_cross_site_post_cannot_delete_a_recipe(client):
    created = client.post("/recipes", data=RECIPE, follow_redirects=False)
    assert created.status_code == 303
    recipe_id = created.headers["location"].rstrip("/").split("/")[-1]

    res = client.post(f"/recipes/{recipe_id}/delete", headers=EVIL, follow_redirects=False)
    assert res.status_code == 403, f"a cross-site delete answered {res.status_code}, not 403"
    assert "Pancakes" in client.get("/").text, "the recipe was deleted by a cross-site request"


def test_TST_040_a_same_origin_post_still_works(client):
    res = client.post("/recipes", data=RECIPE, headers=SAME, follow_redirects=False)
    assert res.status_code == 303, f"a same-origin create answered {res.status_code}, not 303"


def test_TST_040_a_post_without_origin_still_works(client):
    """curl and the deploy check send no Origin; the guard must not break the only REQ-103 verifier."""
    res = client.post("/recipes", data=RECIPE, follow_redirects=False)
    assert res.status_code == 303, f"an origin-less create answered {res.status_code}, not 303"
