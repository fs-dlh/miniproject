"""Settings: environment variables only, each with a default (see STACK.md)."""

import os
from pathlib import Path


def port() -> int:
    return int(os.environ.get("PORT", "8000"))


def host() -> str:
    return os.environ.get("HOST", "0.0.0.0")


def db_path() -> Path:
    """$DATA_DIR/$DB_FILE — /data/app.db on the server, ./data/app.db on your laptop."""
    return Path(os.environ.get("DATA_DIR", "./data")) / os.environ.get("DB_FILE", "app.db")


def max_recipes() -> int:
    """Upper bound on stored recipes — the bound on total growth (RVW-077)."""
    return int(os.environ.get("MAX_RECIPES", "5000"))


def max_body_bytes() -> int:
    """Largest request body the app parses at all — refused before the form is read (RVW-077)."""
    return int(os.environ.get("MAX_BODY_BYTES", "32768"))
