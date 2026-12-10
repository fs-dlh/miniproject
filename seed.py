"""Insert the three demo recipes once:  uv run python -m seed [--yes]

Seeds only an EMPTY recipes table (DEC-004) — a non-empty table is left untouched, so running this
again never resurrects a recipe someone deleted.

The target is `$DATA_DIR/$DB_FILE` (see app/settings.py). Because the default is `./data/app.db` —
the HOME database — the command refuses to run when `DATA_DIR` is unset unless you pass `--yes`.
In the course container, DATA_DIR is already `/data`.
"""

import os
import sys
from pathlib import Path

from app import db, settings

DEMO_RECIPES = [
    {
        "title": "Pancakes",
        "ingredients": "200 g flour\n300 ml milk\n2 eggs\n1 pinch of salt",
        "steps": (
            "Whisk flour, milk, eggs and salt into a smooth batter.\n"
            "Rest the batter 10 min.\n"
            "Fry 2 min per side in a hot pan."
        ),
        "language": "en",
    },
    {
        "title": "Soupe à l'oignon",
        "ingredients": "4 onions\n40 g butter\n1 l beef bouillon\n2 slices of bread",
        "steps": (
            "Slice the onions thinly.\n"
            "Brown them in butter, 20 min.\n"
            "Add the bouillon and simmer 25 min.\n"
            "Top with bread and grill 3 min."
        ),
        "language": "fr",
    },
    {
        "title": "Mercimek çorbası",
        "ingredients": "200 g red lentils\n1 onion\n1 carrot\n1 tbsp butter",
        "steps": (
            "Chop the onion and carrot, soften in butter 5 min.\n"
            "Add the lentils and 1 l water, simmer 25 min.\n"
            "Blend smooth and serve."
        ),
        "language": "tr",
    },
]


def seed(path: Path) -> int:
    """Insert the demo recipes when the table is empty; return how many rows were added."""
    return db.add_recipes(path, DEMO_RECIPES, only_if_empty=True)


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    path = settings.db_path()

    if "DATA_DIR" not in os.environ and "--yes" not in args:
        print(f"Refusing to seed {path}: DATA_DIR is not set, so this is the home database.")
        print("Set DATA_DIR (/data in the course container), or add --yes if this target is intended.")
        return 2

    db.init(path)
    added = seed(path)
    if added:
        print(f"Seeded {added} demo recipes into {path}")
    else:
        print(f"Nothing to do: {path} already holds recipes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
