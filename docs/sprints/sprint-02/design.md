---
gse:
  type: design
  sprint: 2
  branch: gse/sprint-02/integration
  status: approved
  carried_from: null
  created: "2026-12-10"
  updated: "2026-12-10T10:12:42Z"
  traces:
    derives_from: [TASK-002, TASK-003]
    implements: [REQ-001, REQ-002, REQ-003, REQ-004, REQ-005]
    tested_by: [TST-001, TST-002, TST-003, TST-004, TST-005, TST-006, TST-007, TST-008, TST-009, TST-010, TST-011, TST-012, TST-013, TST-014, TST-015, TST-016]
    decided_by: [DEC-001, DEC-002, DEC-003, DEC-004]
  provenance:
    adopted: "First design document of the project. The architecture it describes already exists in code (sprint 1); it was written down here rather than backdated. Nothing in it is aspirational except the seed module (TASK-002) and the container verification (TASK-003)."
---

# Design — Sprint 2

## Architecture Overview

One long-lived Python process serves server-rendered HTML and owns the only state there is: a single
SQLite file. A separate one-shot command (`python -m seed`) writes that same file before a demo; it is
not loaded by the server and runs only when an operator types it (DES-003). There is no client-side
JavaScript, no second service, no external API, no secret. Phones and tablets on
the home network open the same URL and read the same file; the public course instance runs the same image
against a different database file.

```
browser ──HTTP──> uvicorn ──> FastAPI routes ──> Jinja templates ──> HTML
                                    │
                                    └──> app/db.py ──> SQLite file
```

Two deployment shapes, one codebase:

| Shape | Server | Data | Exposure |
|---|---|---|---|
| Course | one ARM64 container, uvicorn, port 8000 | `/data/recipebox.db` (volume) | public URL, sample data only |
| Home | native, one uvicorn worker, old 1 GB Linux box | `./data/app.db` | LAN only, real recipes |

## Component Diagram

```mermaid
flowchart TB
    Browser["Phone / tablet / laptop<br/>no JavaScript"]
    subgraph Process["one uvicorn process (long-lived)"]
        Routes["app/main.py<br/>routes + validation"]
        Templates["app/templates/*.html<br/>Jinja views"]
        Labels["app/i18n.py<br/>UI labels (en/fr/tr)"]
        Data["app/db.py<br/>schema + queries"]
    end
    Operator["operator, once before a demo"]
    Seed["seed.py — one-shot command<br/>(not loaded by the server)"]
    Settings["app/settings.py<br/>PORT · HOST · DATA_DIR · DB_FILE"]
    DB[("SQLite file<br/>/data/recipebox.db or ./data/app.db")]

    Browser -- "GET / POST forms" --> Routes
    Routes --> Templates
    Routes --> Labels
    Routes --> Data
    Templates --> Labels
    Data --> DB
    Operator -- "python -m seed" --> Seed
    Seed --> DB
    Settings -.-> Routes
    Settings -.-> Data
    Settings -.-> Seed
```

## Components

| Component | Responsibility | Depends on | Requirements |
|---|---|---|---|
| `app/main.py` | the routes: list, search, detail, create, edit, delete-confirm, language switch; input validation | `db`, `i18n`, `settings`, templates | REQ-001…005 |
| `app/db.py` | schema creation and every read/write of `recipes` | `settings` (path only) | REQ-001, REQ-002, REQ-003 |
| `app/i18n.py` | the three label sets and the language names | — | REQ-004 |
| `app/templates/` | the six views; layout in `base.html` | `i18n` (labels passed in) | REQ-001, REQ-002, REQ-004 |
| `app/static/style.css` | phone-first layout, 44 px tap targets | — | REQ-002 |
| `app/settings.py` | the four environment variables | — | REQ-003 |
| `seed.py` *(new)* | insert the three demo recipes once | `db`, `settings` | REQ-005 |
| `app/__main__.py`, `main.py` | start the server; root shim for deploy tooling | `settings` | — |

Dependency direction is one-way: routes → data → settings. No cycles; `i18n` depends on nothing.

## Interface Contracts

### `app/db.py`

| Function | Inputs | Returns | Errors |
|---|---|---|---|
| `init(path)` | DB path | `None` (creates tables) | `sqlite3.OperationalError` if the directory is unwritable |
| `list_recipes(path, query="")` | path, search term | `list[dict]`, newest first; filtered when `query` is non-empty | — (an empty result is a list, not an error) |
| `get_recipe(path, id)` | path, int id | `dict` or `None` | — |
| `add_recipe(path, title, ingredients, steps, language)` | validated fields | the stored `dict` | — (validation happens in the route) |
| `update_recipe(path, id, …)` | path, id, fields | `dict` or `None` when the id is gone | — |
| `delete_recipe(path, id)` | path, id | `bool` (whether a row was removed) | — |
| `lines(text)` | textarea text | non-empty stripped lines | — |
| `search_text(title, ingredients)` | title, ingredients | case-folded haystack | — |

Every function opens and closes its own short connection — safe with FastAPI's thread pool, no shared
transaction state. All SQL is parameterised; no string interpolation of user input anywhere.

### HTTP routes (`app/main.py`)

| Method + path | Input | Success | Failure |
|---|---|---|---|
| `GET /` | `?q=` optional | 200, list page | — |
| `GET /new` | — | 200, empty form | — |
| `POST /recipes` | form: `title`, `ingredients`, `steps`, `language` | 303 → `/recipes/{id}` | **400** + form re-rendered with the message and the typed values kept |
| `GET /recipes/{id}` | — | 200 | 404 |
| `GET /recipes/{id}/edit` | — | 200, pre-filled form | 404 |
| `POST /recipes/{id}` | same form fields | 303 → `/recipes/{id}` | 400 / 404 |
| `GET /recipes/{id}/delete` | — | 200, confirmation page | 404 |
| `POST /recipes/{id}/delete` | — | 303 → `/` | 404 |
| `GET /lang/{code}` | `code ∈ {en, fr, tr}` | 303 + `Set-Cookie: lang` | 404 |

`language ∈ {tr, en, fr, other}`; anything else is stored as `other` rather than rejected — a tampered
select is not a user error worth a 400.

### `seed.py` (new — TASK-002)

```
python -m seed            # inserts 3 recipes only when `recipes` is empty; prints one line
                          # reads DATA_DIR / DB_FILE exactly like the app
exit 0                    # seeded, or nothing to do; a non-empty table is not an error
```

## Data Model

```sql
CREATE TABLE IF NOT EXISTS recipes (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT NOT NULL,
    ingredients TEXT NOT NULL,   -- one per line
    steps       TEXT NOT NULL,   -- one per line
    language    TEXT NOT NULL,   -- tr | en | fr | other
    search_text TEXT NOT NULL,   -- casefolded title + ingredients, written by the app
    created_at  TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
```

**No index on `search_text`** — `instr()` cannot use one, and the table holds tens of rows, not millions.
Recorded here so the absence reads as a decision, not an omission; the trigger to add a real index is
`FTS5`, which would be a different design.

`search_text` is derived state: it is rewritten on every insert and update, and a database written by
anything other than `app/db.py` would leave it stale. The app is the only writer.

## Shared State

| Name | Scope | Mechanism | Rationale | Traces |
|---|---|---|---|---|
| `recipes` (the whole table) | every page, every device | the single SQLite file on the server | the requirement that makes this a server app at all: one box, many screens | REQ-003 |
| `ui_language` | every page | `lang` cookie, `httponly`, `samesite=lax`, set by `GET /lang/{code}` | the labels must stay switched while she moves between list, recipe and form | REQ-004 |
| `search_query` | list page only | URL query parameter `q` | deliberately *not* stored: a refresh keeps the search, a new tab starts clean, and no session state exists to leak | REQ-002 |

**No client-side state exists** — there is no JavaScript, so no store, no context, no local storage.
The only per-user state is the language cookie.

## Technology Choices

| Choice | Why | Decision |
|---|---|---|
| FastAPI + Jinja2, server-rendered | every requirement is a form POST plus a query; no client framework to build or ship | DEC-001 |
| SQLite via stdlib `sqlite3` | embedded, one file, survives restarts; the whole dataset is a few hundred KB | DEC-001 |
| `search_text` + `instr()` | SQLite folds ASCII only; Turkish `ğ/ı` and French accents need casefolding done in Python | DEC-002 |
| No `/api/` routes | nothing in the browser calls them | DEC-003 |
| uvicorn, one worker | one small app, one SQLite writer; gunicorn/waitress only add moving parts | — |

## Design Decisions

**DES-001 — Layered single-process architecture (adopted).**
Routes hold HTTP concerns (validation, status codes, redirects); `db.py` holds SQL and nothing else;
templates receive finished view dicts. Consequence: a route test needs no template assertions to prove
the data layer, and vice versa. Traces: REQ-001…005.

**DES-002 — Recipes stored with a derived `search_text` column (adopted).**
One haystack per row, written at insert/update time. Consequence: search is a single `instr()` and the
cost of a wrong write shows up as a missing result, covered by TST-008. Traces: REQ-002, DEC-002.

**DES-003 — Seeding is a manual command that refuses a non-empty table (new).**
`python -m seed` inserts only when the table holds no row — the existence check and the inserts share one
`BEGIN IMMEDIATE` transaction, so a crash leaves the table empty and two concurrent runs cannot double-seed.
No startup hook, no route, no marker table.
Consequence: the course instance is seeded explicitly before a demo, and a re-run is a no-op.
Traces: REQ-005, DEC-004, TASK-002.

## Security Notes

Design-level pass, run **inline** (no separate `security-auditor` context was spawned — the surface is
one unauthenticated CRUD app and five requirements):

| Finding | Severity | Note |
|---|---|---|
| The public demo is writable by anyone with the URL | **accepted** | Card-accepted design: sample data only, `/data/recipebox.db`; the home instance is a different file on a different network |
| No CSRF token on any form | low | No authentication exists, so there is no privileged action to forge. If a login is ever added, CSRF must be added in the same change |
| No rate limiting on writes | low | Public sample-data demo; a flood is a nuisance, not a data loss |
| SQL injection | none | every query parameterised; no string-built SQL with user input |
| Secrets | none | the app holds no credential, token or key |
| `lang` cookie | none | `httponly` + `samesite=lax`; value whitelisted against the three label sets |

The trust boundary is the network, not the code: home = LAN, course = public + disposable data. That is
the card's position and this design keeps it.

## Inform-tier Decisions

Accepted by the user, 2026-12-10:

- Seed ships as `python -m seed` — not a startup hook, not a route.
- Component diagram in Mermaid (renders in the GitHub file view, no tooling to install).
- Interface contracts written as tables rather than prose.
- `DES-` numbering starts at 001 in this sprint.
