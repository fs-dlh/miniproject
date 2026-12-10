"""Input validation shared by the web form and the seed command.

Kept out of `app/main.py` on purpose: importing that module builds the app (and therefore a database), so a
CLI such as `python -m seed` must not import it. RVW-017.
"""

from app.text import lines

RECIPE_LANGUAGE_CODES = ("tr", "en", "fr", "other")
MAX_TITLE = 200


class InvalidRecipe(Exception):
    """A field the caller refuses; `key` names the message in `app.i18n.LABELS`."""

    def __init__(self, key: str):
        self.key = key


def clean_recipe(title: str, ingredients: str, steps: str, language: str) -> dict:
    """Validate what was submitted and normalise it: one entry per line, no blank lines."""
    title = " ".join(title.split())
    if not title:
        raise InvalidRecipe("title_required")
    if len(title) > MAX_TITLE:
        raise InvalidRecipe("title_too_long")
    ingredient_lines = lines(ingredients)
    if not ingredient_lines:
        raise InvalidRecipe("ingredients_required")
    step_lines = lines(steps)
    if not step_lines:
        raise InvalidRecipe("steps_required")
    if language not in RECIPE_LANGUAGE_CODES:
        language = "other"
    return {
        "title": title,
        "ingredients": "\n".join(ingredient_lines),
        "steps": "\n".join(step_lines),
        "language": language,
    }
