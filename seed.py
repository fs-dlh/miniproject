"""Insert the three demo recipes once:  uv run python -m seed

Seeds only an EMPTY recipes table (DEC-004). A non-empty table is left untouched, so running this
again never resurrects a recipe someone deleted, and it can never touch the home instance's data.
Reads DATA_DIR / DB_FILE exactly like the app (see app/settings.py).
"""

from pathlib import Path

from app import db, settings

DEMO_RECIPES = [
    {
        "title": "Pancakes",
        "ingredients": "Flour\nMilk\nEggs",
        "steps": "Mix the batter until smooth.\nFry until golden on both sides.",
        "language": "en",
    },
    {
        "title": "Soupe à l'oignon",
        "ingredients": "Oignons\nBeurre\nBouillon",
        "steps": "Faire revenir les oignons.\nMijoter 30 minutes.",
        "language": "fr",
    },
    {
        "title": "Mercimek çorbası",
        "ingredients": "Mercimek\nSoğan\nHavuç",
        "steps": "Sebzeleri kavur.\nMercimeği ekle ve pişir.",
        "language": "tr",
    },
]


def seed(path: Path) -> int:
    """Insert the demo recipes when the table is empty; return how many rows were added."""
    if db.list_recipes(path):
        return 0
    for recipe in DEMO_RECIPES:
        db.add_recipe(path, **recipe)
    return len(DEMO_RECIPES)


def main() -> None:
    path = settings.db_path()
    db.init(path)
    added = seed(path)
    if added:
        print(f"Seeded {added} demo recipes into {path}")
    else:
        print(f"Nothing to do: {path} already holds recipes")


if __name__ == "__main__":
    main()
