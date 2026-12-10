# The stack of this project — read this before you change the code

Python web app: FastAPI serves HTML pages (Jinja2 templates) and a JSON API; the database is SQLite
(`sqlite3`, part of Python). Dependencies are managed with `uv`. One container on the course server
(ARM64, 512 MB). Follow this structure; do not add a JavaScript framework, a second service or a
database server.

The project itself is described in `docs/project.md`: the example app of the starter (its table,
routes, pages and tests) is only a model — replace it with the features of the project.

## Structure

| Path | What it holds |
|---|---|
| `app/db.py` | the database: tables (`CREATE TABLE IF NOT EXISTS` in `SCHEMA`) and the functions that read and write them |
| `app/main.py` | the routes in `create_app`: pages (`GET /`, form `POST /items`) and the JSON API under `/api/` |
| `app/templates/` | the pages (Jinja2); `base.html` holds the layout, each page `{% extends "base.html" %}` |
| `app/static/` | CSS, images, small scripts, served under `/static/` |
| `app/settings.py` | the settings below, read from the environment |
| `app/__main__.py` | starts the server: `python -m app` |
| `tests/` | pytest; each test gets an empty database in `tmp_path` through `create_app(path)` |
| `Dockerfile` | build (tests run) and run; the course server builds it as is |

## Settings (environment variables, never hard-coded)

| Variable | Default on your laptop | In the container |
|---|---|---|
| `PORT` | 8000 | `ARG PORT` in the Dockerfile |
| `HOST` | 0.0.0.0 | 0.0.0.0 |
| `DATA_DIR` | `./data` (ignored by git) | `/data` — the only folder the course server keeps across deployments |
| `DB_FILE` | `app.db` | `<app name>.db` — all your apps share one `/data` folder on the course server |

## How to add…

- **A table**: one more `CREATE TABLE IF NOT EXISTS` in `SCHEMA` (`app/db.py`), plus its functions next to
  `list_items` / `add_item`. Never drop or rename a table that holds data on the server.
- **A route**: in `create_app` (`app/main.py`); validate the input and answer 400 when it is wrong; a
  test in `tests/` first.
- **A page**: a template in `app/templates/` that extends `base.html`, and a `GET` route that renders it.
- **A dependency**: `uv add <name>` (runtime) or `uv add --dev <name>` (tests only); commit
  `pyproject.toml` and `uv.lock` together. Pure Python or packages with ARM64 wheels only.

## The deployment contract (the ARG lines at the top of the Dockerfile)

| ARG | Here | Meaning |
|---|---|---|
| `PORT` | 8000 | the app listens on `0.0.0.0:$PORT` |
| `TEST_CMD` | `uv run --frozen pytest -q` | the tests, run during the build: a failing test stops the deployment |
| `APP_MODULE` | `app` | the package started with `python -m APP_MODULE` (its `__main__.py` starts the server) |
| `HEALTH_PATH` | `/` | the page that must answer 200 |

Change a value only there; the rest of the Dockerfile follows. `~/ai4se/ai4se-kit/tutor stack py --check`
lists what the project does not meet yet.

## Adapt an existing project (a project you already had)

Keep its code and structure. In its folder: `~/ai4se/ai4se-kit/tutor stack py --adapt` copies only this
file, the Dockerfile, `.dockerignore` and the missing `.gitignore` lines, then lists what is missing (add
`--set APP_MODULE=<your package>` when your code is not in `app/`). Then make the project meet the contract:
`pyproject.toml` and `uv.lock` (from `requirements.txt`: `uv init --bare`, then `uv add` each dependency and
`uv add --dev pytest`); `<APP_MODULE>/__main__.py` starts the server on `0.0.0.0` and the port read from
`PORT` (default 8000); the data go under `DATA_DIR` (default `./data`). Run `tutor stack py --check` until it
says « met », then build locally: `docker build -t test .`

## Commands

`uv sync` · `uv run pytest` · `uv run python -m app --reload` (http://localhost:8000) ·
`uv run python -m app` (as in the container).

## Deploy

`/gse-deploy` uses this `Dockerfile` as is: keep its contract ARG lines and `DATA_DIR=/data`. The tests run during the build: a failing test stops the deployment.
After the first successful deployment, run `~/ai4se/ai4se-kit/tutor data` once so that `/data` survives
redeployments.
