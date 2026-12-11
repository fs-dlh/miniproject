"""TST-041…044 — the proposal page (REQ-007, REQ-104), written before the page exists.

These are the sprint's acceptance tests, committed red: `GET /propose` does not exist yet, so every one of
them fails on a missing route. That is the point — PRODUCE turns them green, and a later change that breaks
the ranking order or the bounds fails here instead of at the demo.

TST-041 ranking and completeness · TST-042 normalisation · TST-043 the page in three languages ·
TST-044 the bounds (worst-case request, response cap, growth ratio).
"""

import html
import time

import pytest
from fastapi.testclient import TestClient

from app.i18n import LABELS
from app.main import create_app

PANCAKES = {"title": "Pancakes", "ingredients": "flour\nmilk\neggs", "steps": "Mix.\nFry.", "language": "en"}
CREPES = {"title": "Crepes", "ingredients": "flour\nmilk", "steps": "Mix.\nFry thin.", "language": "en"}
SOUPE = {"title": "Onion soup", "ingredients": "onions\nbutter\nbouillon\nbread", "steps": "Cook.", "language": "en"}

ODD_LINES = {
    "title": "Odd lines",
    "ingredients": "1 pinch of salt\n2 slices of bread\nsome salt\n200 g red lentils\n2 eggs",
    "steps": "Cook.",
    "language": "en",
}


def _app_with(tmp_path, *recipes):
    client = TestClient(create_app(tmp_path / "propose.db"))
    for recipe in recipes:
        assert client.post("/recipes", data=recipe, follow_redirects=False).status_code == 303
    return client


def _propose(client, *selected, lang=None):
    cookies = {"lang": lang} if lang else None
    return client.get("/propose", params=[("with", s) for s in selected], cookies=cookies)


@pytest.fixture
def client(tmp_path):
    return _app_with(tmp_path, PANCAKES, CREPES, SOUPE)


def test_TST_041_complete_matches_come_first_and_partials_name_what_is_missing(client):
    """REQ-007 c1–c4: one total order, complete before partial, missing ingredients named."""
    # `onions` is selected so the soup is a *partial* match; without it the soup matches nothing and is
    # correctly absent, which the first draft of this test got wrong.
    res = _propose(client, "flour", "milk", "eggs", "onions")
    assert res.status_code == 200
    page = html.unescape(res.text)

    pancakes, crepes, soupe = page.index("Pancakes"), page.index("Crepes"), page.index("Onion soup")
    assert pancakes < crepes < soupe, "complete matches must precede partial ones"

    complete_word = page.count("you have everything")
    assert complete_word == 2, f"Pancakes and Crepes are complete, found {complete_word} markers"
    assert "butter" in page and "bouillon" in page, "a partial match must name what is missing"


def test_TST_041b_no_match_says_so_and_proposes_nothing(tmp_path):
    """REQ-007 c4."""
    client = _app_with(tmp_path, PANCAKES)
    res = _propose(client, "saffron")
    assert res.status_code == 200
    assert "Nothing matches yet" in res.text
    assert "Pancakes" not in res.text


def test_TST_042_normalisation_is_the_closed_rule_set_and_matches_both_ways(tmp_path):
    """REQ-007 c5–c6: the four worked examples of the closed rule set, and symmetric matching."""
    client = _app_with(tmp_path, ODD_LINES)
    for term in ("salt", "bread", "lentils"):
        page = _propose(client, term).text
        assert "Odd lines" in page, f"{term!r} should match the line it appears in"
    assert "Odd lines" in _propose(client, "2 eggs").text, "her typed '2 eggs' must match a stored 'eggs'"


def test_TST_042b_normalise_is_the_closed_rule_set():
    """REQ-007 c6 — exact equality. Containment on the page passes with a no-op `normalise` (RVW-103);
    only asserting the function itself constrains the quantity strip, the closed unit list, the article
    strip and the plural rule."""
    from app.propose import normalise

    assert normalise("1 pinch of salt") == "salt"
    assert normalise("2 slices of bread") == "bread"
    assert normalise("some salt") == "salt"
    assert normalise("200 g red lentils") == "red lentil"
    assert normalise("2 eggs") == "egg"
    assert normalise("Flour") == "flour"
    # the list is closed: a plausible unit that is not on it must not be stripped
    assert normalise("1 tablespoon of honey") == "tablespoon of honey"


def test_TST_043_the_page_speaks_all_three_languages(client):
    """REQ-004: no literal text; the keys exist in en, fr and tr and the page renders in each."""
    keys = [k for k in LABELS["en"] if k.startswith("propose_")]
    assert len(keys) >= 10, f"expected the eleven preview keys, found {keys}"
    for lang in ("en", "fr", "tr"):
        missing = [k for k in keys if k not in LABELS[lang]]
        assert not missing, f"{lang} is missing {missing}"
        res = _propose(client, "flour", lang=lang)
        assert res.status_code == 200, f"/propose answered {res.status_code} under {lang}"
        assert LABELS[lang]["propose_title"] in html.unescape(res.text)


def test_TST_044_the_proposal_is_bounded(tmp_path):
    """REQ-104 c4–c5: the worst-case request is refused, and the response is capped."""
    client = _app_with(tmp_path, PANCAKES, SOUPE)

    # The design allows 20 selections; it refuses 21, or one longer than MAX_FIELD. Note that a query of
    # 20 × MAX_FIELD (164 kB) never reaches the app at all — httpx refuses to build the URL, and uvicorn and
    # the proxy cap the request line far below it. The 20-selection case is asserted at a realistic size.
    allowed = _propose(client, *(["flour"] * 19 + ["milk"]))
    assert allowed.status_code == 200, f"20 selections answered {allowed.status_code}, expected 200"
    too_many = _propose(client, *(["flour"] * 21))
    assert too_many.status_code == 400, f"21 selections answered {too_many.status_code}, expected 400"
    too_long = _propose(client, "x" * 8193)
    assert too_long.status_code == 400, f"a 8193-byte selection answered {too_long.status_code}, expected 400"

    # The page submits ONE textarea value; 21 lines inside it must be refused (RVW-101).
    packed = "\n".join(f"ing{n}" for n in range(21))
    packed_res = client.get("/propose", params=[("with", packed)])
    assert packed_res.status_code == 400, (
        f"21 newline-separated selections in one value answered {packed_res.status_code}, expected 400")

    many = TestClient(create_app(tmp_path / "many.db"))
    for n in range(30):
        many.post("/recipes", data={"title": f"Partial {n:02d}", "ingredients": "flour\nyeast",
                                    "steps": "Bake.", "language": "en"}, follow_redirects=False)
    res = _propose(many, "flour")
    assert res.status_code == 200
    assert len([line for line in res.text.splitlines() if "Partial " in line]) <= 25
    assert "more" in res.text, "the omitted matches must be stated, not silently dropped"

    # Every recipe is a COMPLETE match here: the render budget must bound the page anyway (RVW-105).
    full = TestClient(create_app(tmp_path / "full.db"))
    for n in range(30):
        full.post("/recipes", data={"title": f"Complete {n:02d}", "ingredients": "flour",
                                    "steps": "Bake.", "language": "en"}, follow_redirects=False)
    complete_res = _propose(full, "flour")
    assert complete_res.status_code == 200
    listed = [line for line in complete_res.text.splitlines() if "Complete " in line]
    assert len(listed) <= 25, f"{len(listed)} complete matches rendered, the budget is 25"
    assert "more" in complete_res.text


def test_TST_044b_cost_does_not_grow_with_the_square_of_the_store(tmp_path):
    """REQ-104 c3: the ratio gate — 10× the recipes must not cost 10× the time per recipe."""
    def timed(count):
        client = TestClient(create_app(tmp_path / f"scale-{count}.db"))
        for n in range(count):
            client.post("/recipes", data={"title": f"R{n}", "ingredients": "flour\nyeast\nwater",
                                          "steps": "Bake.", "language": "en"}, follow_redirects=False)
        start = time.perf_counter()
        for _ in range(5):
            assert _propose(client, "flour", "yeast").status_code == 200
        return (time.perf_counter() - start) / 5

    small, large = timed(50), timed(500)
    assert large <= small * 10, f"500 recipes took {large:.3f}s vs {small:.3f}s at 50 — cost grows too fast"
