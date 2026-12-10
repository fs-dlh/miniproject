"""Entry point for tools that look for main.py at the root (e.g. /gse-deploy's checks).
The app itself lives in app/; start it with: uv run python -m app"""

from app.main import app  # noqa: F401
