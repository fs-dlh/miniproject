"""The web app: HTML pages (Jinja2 templates) for recipes, one SQLite file behind them.

Add a route: one more function here, with its test in tests/test_app.py (see STACK.md).
Pages are server-rendered — no JavaScript — so they work on any phone or tablet at home.
"""

from pathlib import Path
from urllib.parse import urlsplit

from fastapi import FastAPI, Form, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, PlainTextResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

from app import db, settings
from app.i18n import LABELS, RECIPE_LANGUAGES, UI_LANGUAGES
from app.propose import MAX_SELECTIONS, MAX_SHOWN, READ_LIMIT, normalise, propose
from app.validation import MAX_FIELD, InvalidRecipe, clean_recipe

HERE = Path(__file__).parent
COOKIE = "lang"
COOKIE_MAX_AGE = 60 * 60 * 24 * 365


def create_app(db_path: Path | None = None) -> FastAPI:
    path = db_path or settings.db_path()
    db.init(path)
    app = FastAPI()

    @app.middleware("http")
    async def refuse_cross_site_writes(request: Request, call_next):
        """RVW-087: a state-changing request must come from this origin.

        The demo is public and unauthenticated by decision; without this, any page a visitor loads can
        POST `/recipes/<id>/delete` and wipe it. Since `/data` persists and `seed.py` refills only a
        completely empty table, a partial deletion is permanent. A request with neither Origin nor
        Referer is allowed on purpose: curl and the deploy check send none, and a browser sends Origin
        on cross-site POSTs.
        """
        if request.method in ("POST", "PUT", "PATCH", "DELETE"):
            source = request.headers.get("origin") or request.headers.get("referer")
            host = request.headers.get("host")
            if source and host and urlsplit(source).netloc != host:
                return PlainTextResponse("Cross-site request refused.", status_code=403)
        return await call_next(request)

    @app.middleware("http")
    async def refuse_oversized_bodies(request: Request, call_next):
        """RVW-077: reject on the declared size, before any form parsing buffers the body.

        The public instance accepts anonymous writes and its /data is shared with a whole course;
        a request may not carry an unbounded payload into this process.
        """
        declared = request.headers.get("content-length")
        if declared and declared.isdigit() and int(declared) > settings.max_body_bytes():
            return PlainTextResponse("Request body too large.", status_code=413)
        return await call_next(request)


    app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")
    # StrictUndefined: a key missing from the active dictionary raises instead of rendering blank (RVW-108).
    templates = Jinja2Templates(env=Environment(
        loader=FileSystemLoader(HERE / "templates"),
        autoescape=select_autoescape(),
        undefined=StrictUndefined))

    def ui_language(request: Request) -> str:
        code = request.cookies.get(COOKIE, "en")
        return code if code in LABELS else "en"

    def render(request: Request, name: str, **context):
        lang = ui_language(request)
        return templates.TemplateResponse(
            request,
            name,
            {
                "lang": lang,
                "t": LABELS[lang],
                "ui_languages": UI_LANGUAGES,
                "recipe_languages": RECIPE_LANGUAGES[lang],
                **context,
            },
        )

    def view(recipe: dict) -> dict:
        """A stored row, ready for a template."""
        lang = RECIPE_LANGUAGES["en"]  # names are replaced per request below
        return {
            **recipe,
            "ingredient_lines": db.lines(recipe["ingredients"]),
            "step_lines": db.lines(recipe["steps"]),
            "language_name": lang.get(recipe["language"], lang["other"]),
        }

    def view_for(request: Request, recipe: dict) -> dict:
        lang = ui_language(request)
        return {
            **view(recipe),
            "language_name": RECIPE_LANGUAGES[lang].get(
                recipe["language"], RECIPE_LANGUAGES[lang]["other"]
            ),
        }

    def not_found(request: Request):
        res = render(request, "not_found.html")
        res.status_code = 404
        return res

    # ---- pages ----
    @app.get("/", response_class=HTMLResponse)
    def home(request: Request, q: str = ""):
        recipes = [view_for(request, r) for r in db.list_recipes(path, q)]
        return render(request, "index.html", recipes=recipes, q=q)

    @app.get("/propose", response_class=HTMLResponse)
    def propose_page(request: Request, with_: list[str] = Query(default=[], alias="with")):
        """REQ-007 — propose recipes from the ingredients she names, ranked, with what is missing.

        The bounds are the design's (`DES-011`): at most 20 selections of at most MAX_FIELD characters, a
        purpose-built read that never touches the steps column, and at most 25 partial matches shown.
        """
        if len(with_) > MAX_SELECTIONS:
            raise HTTPException(status_code=400, detail=f"at most {MAX_SELECTIONS} ingredients")
        if any(len(value) > MAX_FIELD for value in with_):
            raise HTTPException(status_code=400, detail=f"one ingredient exceeds {MAX_FIELD} characters")

        selected, seen = [], set()
        for value in with_:
            for part in value.splitlines():
                part = part.strip()
                if not part:
                    continue
                key = normalise(part)
                if key and key not in seen:
                    seen.add(key)
                    selected.append(part)
        # The bound applies to the SELECTIONS, not to the query parameters: the page submits one textarea
        # value, so counting parameters let thousands of lines through (RVW-101).
        if len(selected) > MAX_SELECTIONS:
            raise HTTPException(status_code=400, detail=f"at most {MAX_SELECTIONS} ingredients")
        if sum(len(part) for part in selected) > MAX_FIELD:
            raise HTTPException(status_code=400, detail=f"the selection exceeds {MAX_FIELD} characters in total")

        terms = [normalise(part) for part in selected]
        rows = db.ingredients_index(path, terms, READ_LIMIT) if selected else []
        ranked = propose(rows, selected) if rows else []
        shown = ranked[:MAX_SHOWN]
        omitted = max(0, len(ranked) - len(shown))

        return render(request, "propose.html",
                      typed="\n".join(with_), understood=selected,
                      results=shown, omitted=omitted, empty_box=not db.has_recipes(path))

    @app.get("/new", response_class=HTMLResponse)
    def new_recipe(request: Request):
        empty = {"id": None, "title": "", "ingredients": "", "steps": "", "language": "tr"}
        return render(request, "form.html", recipe=empty, error="")

    @app.post("/recipes")
    def create_recipe(
        request: Request,
        title: str = Form(""),
        ingredients: str = Form(""),
        steps: str = Form(""),
        language: str = Form("tr"),
    ):
        try:
            clean = clean_recipe(title, ingredients, steps, language)
        except InvalidRecipe as invalid:
            typed = {"id": None, "title": title, "ingredients": ingredients, "steps": steps,
                     "language": language}
            res = render(request, "form.html", recipe=typed, error=LABELS[ui_language(request)][invalid.key])
            res.status_code = 400
            return res
        # RVW-111: the cap is enforced by the INSERT itself, so two concurrent writes cannot both pass.
        recipe = db.add_recipe_within_cap(path, settings.max_recipes(), **clean)
        if recipe is None:
            typed = {"id": None, "title": title, "ingredients": ingredients, "steps": steps,
                     "language": language}
            res = render(request, "form.html", recipe=typed,
                         error=LABELS[ui_language(request)]["too_many_recipes"])
            res.status_code = 507
            return res
        return RedirectResponse(f"/recipes/{recipe['id']}", status_code=303)

    @app.get("/recipes/{recipe_id}", response_class=HTMLResponse)
    def show_recipe(request: Request, recipe_id: int):
        recipe = db.get_recipe(path, recipe_id)
        if recipe is None:
            return not_found(request)
        return render(request, "recipe.html", recipe=view_for(request, recipe))

    @app.get("/recipes/{recipe_id}/edit", response_class=HTMLResponse)
    def edit_recipe(request: Request, recipe_id: int):
        recipe = db.get_recipe(path, recipe_id)
        if recipe is None:
            return not_found(request)
        return render(request, "form.html", recipe=recipe, error="")

    @app.post("/recipes/{recipe_id}")
    def update_recipe(
        request: Request,
        recipe_id: int,
        title: str = Form(""),
        ingredients: str = Form(""),
        steps: str = Form(""),
        language: str = Form("tr"),
    ):
        if db.get_recipe(path, recipe_id) is None:
            return not_found(request)
        try:
            clean = clean_recipe(title, ingredients, steps, language)
        except InvalidRecipe as invalid:
            typed = {"id": recipe_id, "title": title, "ingredients": ingredients, "steps": steps,
                     "language": language}
            res = render(request, "form.html", recipe=typed, error=LABELS[ui_language(request)][invalid.key])
            res.status_code = 400
            return res
        db.update_recipe(path, recipe_id, **clean)
        return RedirectResponse(f"/recipes/{recipe_id}", status_code=303)

    @app.get("/recipes/{recipe_id}/delete", response_class=HTMLResponse)
    def confirm_delete(request: Request, recipe_id: int):
        recipe = db.get_recipe(path, recipe_id)
        if recipe is None:
            return not_found(request)
        return render(request, "confirm_delete.html", recipe=view_for(request, recipe))

    @app.post("/recipes/{recipe_id}/delete")
    def delete_recipe(request: Request, recipe_id: int):
        if not db.delete_recipe(path, recipe_id):
            return not_found(request)
        return RedirectResponse("/", status_code=303)

    # ---- the interface language (a cookie, no JavaScript, no account) ----
    @app.get("/lang/{code}")
    def set_language(code: str, request: Request):
        if code not in LABELS:
            raise HTTPException(status_code=404, detail="unknown language")
        back = request.headers.get("referer") or "/"
        if not back.startswith(str(request.base_url)):
            back = "/"
        res = RedirectResponse(back, status_code=303)
        res.set_cookie(COOKIE, code, max_age=COOKIE_MAX_AGE, samesite="lax", httponly=True)
        return res

    return app


app = create_app()
