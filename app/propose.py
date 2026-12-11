"""Propose recipes from the ingredients on hand — REQ-007, DES-011.

Two pure functions, no I/O:

    normalise(line)                 the closed rule set of REQ-007 c6
    propose(recipes, selected)      the total order of REQ-007 c2–c4

`normalise` lives here (not in `db`) so the search filter (TASK-014) and the ingredient vocabulary (TASK-019)
import it instead of reimplementing it — the failure DEC-021 exists to prevent.
"""

import re

from app.text import fold

# A closed list, not "anything that looks like a unit": a rule that guesses is worse than a rule that misses,
# because a missed unit leaves a token that simply fails to match.
UNITS = frozenset({
    "g", "kg", "mg", "ml", "cl", "dl", "l", "tbsp", "tsp", "cup", "cups",
    "pinch", "pinches", "slice", "slices", "clove", "cloves", "can", "cans",
})

# Stripped after the unit, never before it: `1 pinch of salt` -> `salt`, `some salt` -> `salt`.
ARTICLES = frozenset({"a", "an", "the", "of", "some", "any", "one"})

MAX_SELECTIONS = 20
MAX_SHOWN = 25          # one budget for the whole list, complete and partial alike (RVW-105)
READ_LIMIT = 2000      # recipes the read may materialise; not the write ceiling (RVW-102)

QUANTITY = re.compile(r"^\s*\d+(?:[.,/]\d+)?\s*")
BOUNDARY = re.compile(r"\b")


def _singular(word: str) -> str:
    """One English plural rule, applied to every token — `tomatoes` must not become `tomatoe` (RVW-107)."""
    word = word.rstrip(".,;:")
    if len(word) > 3 and word.endswith("oes"):
        return word[:-2]
    if len(word) > 3 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 3 and word.endswith(("ches", "shes", "sses", "xes")):
        return word[:-2]
    if len(word) > 2 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def normalise(line: str) -> str:
    """Fold case and accents, drop a leading quantity + unit + article, singularise the last word."""
    text = QUANTITY.sub("", fold(line).strip(), count=1)
    words = text.split()
    while words and words[0] in UNITS:
        words = words[1:]
    while words and words[0] in ARTICLES:
        words = words[1:]
    return " ".join(_singular(word) for word in words)


def matches(one: str, other: str) -> bool:
    """Symmetric word-boundary containment: `egg` finds `2 eggs`, and `2 eggs` finds `egg`."""
    if not one or not other:
        return False
    if one == other:
        return True
    return (re.search(rf"\b{re.escape(one)}\b", other) is not None
            or re.search(rf"\b{re.escape(other)}\b", one) is not None)


def propose(recipes: list[dict], selected: list[str]) -> list[dict]:
    """Return matches in one total order: complete first, then partial; nothing that matches none.

    A *complete* match has every one of its ingredients in the selection; a *partial* match has at least one.
    Missing ingredients are reported as the **original** lines she typed, never the normalised form.
    """
    wanted = [want for want in (normalise(s) for s in selected) if want]
    complete: list[dict] = []
    partial: list[dict] = []

    for recipe in recipes:
        pairs = [(raw, normalise(raw)) for raw in recipe["ingredients"].splitlines() if raw.strip()]
        if not pairs:
            continue
        matched = [raw for raw, norm in pairs if any(matches(norm, want) for want in wanted)]
        if not matched:
            continue
        missing = [raw for raw, norm in pairs if raw not in matched]
        entry = {
            "id": recipe["id"],
            "title": recipe["title"],
            "language": recipe.get("language", "en"),
            "used": len(matched),
            "missing": missing,
        }
        (partial if missing else complete).append(entry)

    complete.sort(key=lambda r: (-r["used"], r["title"].lower()))
    partial.sort(key=lambda r: (-r["used"], len(r["missing"]), r["title"].lower()))
    return complete + partial
