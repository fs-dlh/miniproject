---
gse:
  type: design
  sprint: 6
  branch: gse/sprint-06/integration
  status: seeded
  carried_from: 5
  created: "2026-12-11"
  updated: "2026-12-11T08:50:08Z"
  traces:
    derives_from: [PLN-004]
    implements: [REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, REQ-101, REQ-102, REQ-103]
    decided_by: [DEC-001, DEC-002, DEC-003, DEC-005, DEC-014, DEC-016, DEC-017]
  provenance:
    note: "System overview only, carried by /gse:compound Step 4.5 from sprints 2-5. No DES- decision is carried: DES-009/DES-010 belong to sprint 5. Updated where sprint 5 changed the system — two HTTP middlewares, bounded validation, a versioned deployment layer. Sections not touched by sprint 5 are restated from docs/sprints/sprint-02/design.md through sprint-03's corrections."
---

# Design — Sprint 6 (carried system overview)

> **Six overview sections only.** They describe the whole current system and are updated in place; the latest
> design.md is therefore always complete. **DES- decisions are per sprint and not carried** — sprint 5's are
> `DES-009` (a deploy is evidenced by before/after identifiers) and `DES-010` (the record lives in the TCP), in
> `docs/sprints/sprint-05/design.md`. No pending open question is carried.

## Architecture Overview

_Carried over; last changed in sprint 5 (HTTP middlewares, bounded writes, versioned deployment layer)._

One long-lived Python process serves server-rendered HTML and owns the only state there is: a single SQLite
file. A one-shot command (`python -m seed`) writes that same file; it is not loaded by the server, and since
sprint 5 it also runs as the course deployment's post-deployment step — the deployment may seed, the home
instance never does (DEC-004 amendment, DEC-012). There is no client-side JavaScript, no second service, no
external API. Phones and tablets on the home network open the same URL and read the same file; the public course
instance runs the same image against a different database file.

```
browser ──HTTP──> uvicorn ──> FastAPI (2 middlewares) ──> routes ──> Jinja templates ──> HTML
                                    │                      │
                                    │                      └──> app/db.py ──> SQLite file
                                    └── refuse cross-site writes (403) · refuse oversized bodies (413)
```

Two deployment shapes, one codebase:

| Shape | Server | Data | Exposure | Deployment configuration |
|---|---|---|---|---|
| Course | one ARM64 container built **on** the course host, uvicorn, port 8000 | `/data/recipebox.db`, persistent volume mounted at `/data` | public URL, sample data only | `deploy/coolify.json` (versioned) + `deploy/check_live_config.py` (drift check), both since sprint 5 (DEC-017) |
| Home | native on x86_64, `uv sync` + one uvicorn worker, old 1 GB Linux box, no Docker | `./data/app.db` | LAN only, real recipes | none — `DATA_DIR`/`DB_FILE` and a systemd unit (TASK-004, not yet built) |

## Component Diagram

_Carried over; `app/validation.py` added in sprint 4, the two middlewares and the `deploy/` pair in sprint 5._

```mermaid
flowchart TB
    Browser["Phone / tablet / laptop<br/>no JavaScript"]
    subgraph Process["one uvicorn process (long-lived)"]
        MW["2 HTTP middlewares<br/>origin check (403) · body-size cap (413)"]
        Routes["app/main.py<br/>routes"]
        Valid["app/validation.py<br/>clean_recipe · MAX_TITLE · MAX_FIELD"]
        Templates["app/templates/*.html<br/>Jinja views"]
        Labels["app/i18n.py<br/>UI labels (en/fr/tr)"]
        Data["app/db.py<br/>schema · queries · fold · reindex"]
        Text["app/text.py<br/>lines()"]
    end
    Settings["app/settings.py<br/>PORT · HOST · DATA_DIR · DB_FILE · MAX_RECIPES · MAX_BODY_BYTES"]
    Seed["seed.py — one-shot command<br/>(also the course post-deploy step)"]
    DB[("SQLite file<br/>/data/recipebox.db or ./data/app.db")]
    Cfgs["deploy/coolify.json<br/>deploy/check_live_config.py"]

    Browser -- "GET / POST forms" --> MW
    MW --> Routes
    Routes --> Valid
    Routes --> Templates
    Routes --> Labels
    Routes --> Data
    Templates --> Labels
    Valid --> Text
    Data --> Text
    Data --> DB
    Seed --> Data
    Settings -.-> Routes
    Settings -.-> Data
    Settings -.-> Seed
    Cfgs -.-> DB
```

**Dependency direction is one-way:** `main → validation → text`, `main → db → text`, `main → i18n`,
`seed → validation`, `seed → db`. No cycles; `i18n` and `text` depend on nothing. `app/validation.py` exists so
`seed.py` can validate without importing `app.main` (which builds the app, and a database, at import time).

## Interface Contracts

_Carried over; the HTTP table gained two failure modes in sprint 5, and the deploy contract is new._

### HTTP routes (`app/main.py`)

| Method + path | Input | Success | Failure |
|---|---|---|---|
| `GET /` | `?q=` optional | 200, list page | — |
| `GET /new` | — | 200, empty form | — |
| `POST /recipes` | form: `title`, `ingredients`, `steps`, `language` | 303 → `/recipes/{id}` | **400** + form re-rendered with the message and the typed values kept; **507** when the store holds `MAX_RECIPES` rows (DEC-014) |
| `GET /recipes/{id}` | — | 200 | 404 |
| `GET /recipes/{id}/edit` | — | 200, pre-filled form | 404 |
| `POST /recipes/{id}` | same form fields | 303 → `/recipes/{id}` | 400 / 404 |
| `GET /recipes/{id}/delete` | — | 200, confirmation page | 404 |
| `POST /recipes/{id}/delete` | — | 303 → `/` | 404 |
| `GET /lang/{code}` | `code ∈ {en, fr, tr}` | 303 + `Set-Cookie: lang` | 404 |

**Cross-cutting, applied before any route (sprint 5):**

| Middleware | Rule | Response |
|---|---|---|
| origin check (RVW-087, TST-040) | a `POST`/`PUT`/`PATCH`/`DELETE` whose `Origin` (or `Referer`) host differs from the `Host` header is refused. A request with **neither** header is allowed on purpose — `curl` and `deploy_check.sh` send none, and a browser sends `Origin` on cross-site POSTs | `403` "Cross-site request refused." |
| body-size cap (RVW-077, TST-039) | a declared `Content-Length` above `MAX_BODY_BYTES` (32768) is refused **before** the form is parsed | `413` "Request body too large." |

`language ∈ {tr, en, fr, other}`; anything else is stored as `other` rather than rejected — a tampered select is
not a user error worth a 400. Field bounds: title ≤ 200 characters, ingredients and steps ≤ `MAX_FIELD` (8192).

### `app/db.py`

| Function | Inputs | Returns | Errors |
|---|---|---|---|
| `init(path)` | DB path | `None` (creates the table, then `reindex`) | `sqlite3.OperationalError` if the directory is unwritable |
| `fold(text)` | any text | case-folded, combining marks dropped (`İÇLİ` → `icli`) | — |
| `reindex(path)` | DB path | number of rows repaired | — |
| `list_recipes(path, query="")` | path, search term | `list[dict]`, newest first; filtered when `query` is non-empty | — (an empty result is a list, not an error) |
| `get_recipe(path, id)` | path, int id | `dict` or `None` | — |
| `count_recipes(path)` | path | row count — the number the write bound checks | — |
| `add_recipe(path, title, ingredients, steps, language)` | validated fields | the stored `dict` | — (validation happens before the call) |
| `add_recipes(path, recipes, only_if_empty=False)` | list of dicts | rows inserted | — (one transaction: all or nothing) |
| `update_recipe(path, id, …)` | path, id, fields | `dict` or `None` when the id is gone | — |
| `delete_recipe(path, id)` | path, id | `bool` (whether a row was removed) | — |

Every function opens and closes its own short connection — safe with FastAPI's thread pool, no shared
transaction state. All SQL is parameterised; no string interpolation of user input anywhere.

### `seed.py`

```
python -m seed            # inserts the 3 demo recipes only when `recipes` is empty; prints one line
                          # reads DATA_DIR / DB_FILE exactly like the app; refuses without DATA_DIR unless --yes
exit 0                    # seeded, or "Nothing to do: … already holds recipes"; a non-empty table is not an error
```

On the course instance the same command is the deployment's post-deployment step, chained with a probe that
prints `GSE-ARCH` / `GSE-MEM` (DEC-012, amended by RVW-092 so a seed failure cannot suppress the probe).

### Deployment contract (`deploy/`, sprint 5, DEC-017)

| File | Contract |
|---|---|
| `deploy/coolify.json` | the deployment's declarative identity and shape: application name/FQDN, build (Dockerfile, `--no-cache`), the persistent storage (`mount_path: /data`, `host_path: null`), and the post-deployment command |
| `deploy/check_live_config.py` | compares that file with the running application's API state; exits non-zero on drift, printing field, live value and committed value |

The live truth is Coolify; the repository is the reviewed copy. A rebuild from the repository alone must
reproduce the volume and the post-deployment step, or the instance silently loses its database (RVW-090).

### Deploy verifier (`tests/e2e/deploy_check.sh`, TST-033, amended by DEC-016)

```
PUBLIC_URL=https://… EXPECTED_HOST=…            tests/e2e/deploy_check.sh add    → prints MARKER_ID=… and MARKER=…
PUBLIC_URL=https://… MARKER_ID=… MARKER=… …     tests/e2e/deploy_check.sh verify → exit 0 only if that exact marker is there
PUBLIC_URL=https://… MARKER_ID=… MARKER=… …     tests/e2e/deploy_check.sh clean  → removes the marker, identity-checked
```

It refuses a non-HTTPS URL, a non-globally-routable host, and a host that does not match `EXPECTED_HOST`; the
marker title carries an unguessable nonce; `verify` asserts and does not delete; every phase prints its own
clock (`PHASE_AT=`). The **record** of the run is the operator's job (DES-010, sprint 5), and `TST-038` parses it.

## Data Model

_Carried over unchanged since sprint 2 (no schema change in sprints 3–5)._

```sql
CREATE TABLE IF NOT EXISTS recipes (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT NOT NULL,
    ingredients TEXT NOT NULL,   -- one per line
    steps       TEXT NOT NULL,   -- one per line
    language    TEXT NOT NULL,   -- tr | en | fr | other
    search_text TEXT NOT NULL,   -- casefolded (and de-accented) title + ingredients, written by the app
    created_at  TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
```

**No index on `search_text`** — `instr()` cannot use one, and the table holds tens of rows, not millions. The
trigger to change that is `FTS5`, which would be a different design.

`search_text` is derived state: rewritten on every insert and update, and repaired at startup by `reindex()` for
rows written under an older folding rule (RVW-002). A database written by anything other than `app/db.py` would
leave it stale; the app is the only writer.

## Shared State

_Carried over; the marker row and the deploy record are sprint 4–5 additions. No application state was added._

| Name | Scope (components) | Mechanism | Rationale | Traces |
|---|---|---|---|---|
| `recipes` (the whole table) | every page, every device | the single SQLite file on the server — a **persistent volume** at `/data` on the course host since sprint 5 | the requirement that makes this a server app at all: one box, many screens | REQ-003 |
| `ui_language` | every page | `lang` cookie, `httponly`, `samesite=lax`, set by `GET /lang/{code}` | the labels must stay switched while she moves between list, recipe and form | REQ-004 |
| `search_query` | list page only | URL query parameter `q` | deliberately *not* stored: a refresh keeps the search, a new tab starts clean, and no session state exists to leak | REQ-002 |
| the marker row | the public instance, deploy phase 1 → 2 | a row in `/data/recipebox.db` titled `GSE probe <ts> <nonce>` | the only object that can prove data survived a container replacement; `clean` removes it after the record is written | REQ-103 (TST-033) |
| the deploy record | one sprint's TCP | a Markdown table in `docs/sprints/sprint-NN/test-reports/deploy-*.md`, parsed by `TST-038` | the evidence contract (DES-009/010, sprint 5) — fields, not prose, so a parser can reject it | REQ-103, REQ-101 |

**No client-side state exists** — there is no JavaScript, so no store, no context, no local storage. The only
per-user state is the language cookie.

## Technology Choices

_Carried over; sprint 5 added no runtime dependency — it added deployment configuration._

| Area | Choice | Rationale | Alternatives Considered |
|---|---|---|---|
| Web framework | FastAPI + Jinja2, server-rendered | every requirement is a form POST plus a query; no client framework to build or ship | React/Express (DEC-001) |
| Storage | SQLite via stdlib `sqlite3` | embedded, one file, survives restarts; the dataset is a few hundred KB | server DB (rejected: one user) |
| Search | `search_text` + `instr()`, folded in Python | SQLite folds ASCII only; Turkish `ğ/ı` and French accents need Python folding | `LIKE`/`lower()` (DEC-002) |
| API surface | HTTP routes only, no `/api/` | nothing in the browser calls them | unused JSON routes (DEC-003) |
| Server | uvicorn, one worker | one small app, one SQLite writer; gunicorn/waitress only add moving parts | — |
| Course deployment | Docker image built on the ARM64 host + Coolify (volume, post-deploy command) | the environment builds what it runs; no cross-build, no multi-arch manifest | cross-build (DEC-005) |
| Deployment configuration | versioned `deploy/coolify.json` + a drift checker | configuration a rebuild depends on must be reviewable and checkable | documenting it in a TCP only (DEC-017) |
| Test gating | pytest + `--cov-fail-under=87` in the image build; visual suite in its own dependency group | one coverage floor, enforced where the whole suite runs | floor in global `addopts` (DES-005) |

## Open Questions

_No pending open question is carried: no sprint artefact holds a `## Open Questions` section, and `OQ-advisor-2`
was resolved by DEC-006._

_None pending._
