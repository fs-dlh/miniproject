"""TST-039 — an anonymous client cannot exhaust the disk behind the public instance.

RVW-077: `POST /recipes` is unauthenticated, only the title was capped, and there was no row cap —
on a host whose `/data` is now persistent and shared with every learner in the course (DEC-012).

The property is a *bound*, not a specific number: whatever the limits are, one request cannot carry
a large payload, one recipe cannot carry a huge field, and the store cannot grow without limit.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import create_app

SMALL = {
    "title": "Pancakes",
    "ingredients": "Flour\nMilk",
    "steps": "Mix.",
    "language": "en",
}


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("MAX_RECIPES", "5000")
    return TestClient(create_app(tmp_path / "limits.db"))


def test_TST_039_an_oversized_field_is_refused(client):
    """A field above the field cap must not reach the database.

    20 kB is above `MAX_FIELD` (8192) and below `MAX_BODY_BYTES` (32768), so this exercises the
    validation path specifically — the body gate is the next test's job. The first draft used 1 MB
    and the body gate answered first, which proved the bound but not *which* bound.
    """
    huge = "x" * 20_000
    res = client.post("/recipes", data={**SMALL, "ingredients": huge}, follow_redirects=False)
    assert res.status_code == 400, f"oversized ingredients answered {res.status_code}, not 400"
    listing = client.get("/").text
    assert "Pancakes" not in listing, "the oversized recipe was stored anyway"


def test_TST_039_an_oversized_body_is_refused_before_parsing(client):
    """A large body is rejected on its size, not after the form has been parsed."""
    res = client.post("/recipes", content=b"x" * 100_000,
                      headers={"content-type": "application/x-www-form-urlencoded"},
                      follow_redirects=False)
    assert res.status_code == 413, f"a 100 kB body answered {res.status_code}, not 413"


def test_TST_039_the_store_refuses_to_grow_past_its_cap(tmp_path, monkeypatch):
    """The row cap is what bounds total growth — per-field caps alone do not."""
    monkeypatch.setenv("MAX_RECIPES", "2")
    client = TestClient(create_app(tmp_path / "cap.db"))

    assert client.post("/recipes", data=SMALL, follow_redirects=False).status_code == 303
    assert client.post("/recipes", data={**SMALL, "title": "Second"},
                       follow_redirects=False).status_code == 303
    third = client.post("/recipes", data={**SMALL, "title": "Third"}, follow_redirects=False)

    assert third.status_code in (429, 507), (
        f"the third recipe was accepted ({third.status_code}) with MAX_RECIPES=2"
    )
    assert "Third" not in client.get("/").text, "the recipe over the cap was stored"
