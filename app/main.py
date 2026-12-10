"""The web app: HTML pages (Jinja2 templates) and a JSON API under /api/.

Add a route: one more function here, with its test in tests/test_app.py (see STACK.md).
"""

from pathlib import Path

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from app import db, settings

HERE = Path(__file__).parent


class ItemIn(BaseModel):
    title: str


def clean_title(title: str) -> str:
    title = title.strip()
    if not 1 <= len(title) <= 200:
        raise HTTPException(status_code=400, detail="title must have 1 to 200 characters")
    return title


def create_app(db_path: Path | None = None) -> FastAPI:
    path = db_path or settings.db_path()
    db.init(path)
    app = FastAPI()
    app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")
    templates = Jinja2Templates(directory=HERE / "templates")

    # ---- pages ----
    @app.get("/", response_class=HTMLResponse)
    def home(request: Request, error: str = ""):
        return templates.TemplateResponse(
            request, "index.html", {"items": db.list_items(path), "error": error}
        )

    @app.post("/items")
    def add_from_form(title: str = Form("")):
        try:
            db.add_item(path, clean_title(title))
        except HTTPException as e:
            return RedirectResponse(f"/?error={e.detail}", status_code=303)
        return RedirectResponse("/", status_code=303)

    # ---- JSON API ----
    @app.get("/api/health")
    def health():
        return {"status": "ok"}

    @app.get("/api/items")
    def api_list():
        return db.list_items(path)

    @app.post("/api/items", status_code=201)
    def api_add(item: ItemIn):
        return db.add_item(path, clean_title(item.title))

    return app


app = create_app()
