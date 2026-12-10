"""Start the server on $HOST:$PORT:  uv run python -m app   (add --reload while you develop)."""

import sys

import uvicorn

from app import settings

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.host(),
        port=settings.port(),
        reload="--reload" in sys.argv,
    )
