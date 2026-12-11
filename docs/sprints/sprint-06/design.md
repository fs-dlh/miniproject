---
gse:
  type: design
  sprint: 6
  branch: gse/sprint-06/integration
  status: approved
  carried_from: 5
  created: "2026-12-11"
  updated: "2026-12-11T09:22:58Z"
  traces:
    derives_from: [PLN-005, TASK-015]
    implements: [REQ-007, REQ-104, REQ-103]
    decided_by: [DEC-021, DEC-022, DEC-023, DEC-024, DEC-025]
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

**Sprint 6 adds no tables.** The three below are designed and approved but not built (`DES-012`…`DES-014`);
each lands in the sprint named beside it.

| Table | Purpose | Built in |
|---|---|---|
| `recipe_ingredients(recipe_id, name, quantity, unit)` | quantities as data, for costing | `TASK-016` |
| `ingredient_prices(name, unit, price_cents, currency = EUR)` | her prices, no stored totals | `TASK-016` |
| `ingredients` + `ingredient_aliases` | cross-language matching | `TASK-019` |

**Write access:** all three are read-only on the public instance. They are edited by a local CLI on the home
machine — with no authentication anywhere, a public editor would be an anonymous one by construction.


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

**No shared state identified for sprint 6 — the proposal is a stateless request.** The selection travels in
the URL (`/propose?with=…`), so two tabs cannot disagree and nothing is stored between requests.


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

## Design Decisions

### DES-011 — The proposal is computed from what is stored, not from a new store

- A single module, `app/propose.py`, exposes two pure functions: `normalise(line: str) -> str` and
  `propose(recipes: list[dict], selected: list[str]) -> list[Proposal]`. Ranking is the total order of
  `REQ-007` c2–c3; matching is symmetric word-boundary containment on the normalised form (`REQ-007` c5–c6).
- The page (`GET /propose?with=flour&with=milk`) passes the selection as repeated query parameters; no
  session, no stored state, no background job.
- **Read contract.** The page must *not* call `list_recipes()`: it reads title + ingredient lines only,
  through a purpose-built query with an explicit `LIMIT`. At `MAX_RECIPES` (5000) the full corpus is ≈40 MB
  of ingredients and ≈83 MB with steps; FastAPI runs sync routes in a thread pool, so a handful of concurrent
  anonymous requests would hold that against `REQ-101` c1's 512 MB ceiling.
- **Response contract.** At most **25 partial matches** are listed, followed by "and N more" — response size
  is bounded independently of how large the store grows.
- **Middleware boundary, stated.** `GET /propose` is outside both existing middlewares: the body cap reads
  `Content-Length` (absent on a GET) and the Origin guard covers writes only. What bounds this route is the
  server's request-line limit plus an explicit rejection at **20 selections** or a selection longer than
  `MAX_FIELD` — both answered with `400`.
- `normalise` lives in its own module so `TASK-014` (search filter) and `TASK-019` (vocabulary) reuse it
  rather than reimplementing it — the failure mode `DEC-021` was written to prevent.
- Traces: REQ-007, REQ-104, DEC-021.

### DES-012 — Ingredients become rows before costing exists (decided now, built in TASK-016's sprint)

- `REQ-001`/`REQ-003` store ingredients as one free-text field today. Costing needs quantity and unit as data,
  and `OQ-004` was resolved as **structure, not parse**: a table
  `recipe_ingredients(recipe_id, name, quantity, unit)`, with the existing text kept as the display source
  until the migration completes.
- This is a **decision for a later sprint** — nothing in sprint 6 changes the schema. It is recorded now so
  that `TASK-015` does not build anything assuming free-text ingredients are permanent.
- Consequence: `TASK-016` is a migration (3–5 points) touching `REQ-001`, `REQ-003`, the form, the seed and
  the tests that write a recipe. Traces: OQ-004, DEC-023, TASK-016.

### DES-013 — Prices are hers, in euros, stored per unit, never as totals

- Table `ingredient_prices(name, unit, price_cents, currency)`, currency fixed to `EUR` (`OQ-005`). A recipe's
  cost is computed at read time as the sum of quantity × unit price; **no total is stored**, so a price change
  shows everywhere without a migration.
- A missing price is displayed as "N ingredients without a price", never as zero.
- **Validation:** `price_cents` is a non-negative integer ≤ 100 000 000, **refused rather than coerced**
  when unparseable. A negative or absurd value never reaches a total.
- **Who may write it:** a local CLI (`python -m prices`) on the home instance. No web route edits prices on
  the public instance, where the table is read-only and may simply be empty.
- Traces: OQ-005, DEC-024, TASK-016.

### DES-014 — A canonical ingredient with per-language aliases, seeded, then hers

- Tables `ingredients(id, canonical)` and `ingredient_aliases(ingredient_id, lang, alias)`, seeded from the
  demo data (`flour`/`farine`/`un`, `butter`/`beurre`, `onion`/`oignon`/`soğan`).
- **Constraints in the schema, not by convention:** `UNIQUE(lang, alias)`; every alias must survive
  `normalise()` as a non-empty string of at least 2 characters, refused otherwise; alias matching runs on the
  **same** `normalise()` `DES-011` mandates, so the vocabulary cannot acquire a second folding rule.
- **Precedence** when a selection resolves to several canonical ingredients: exact canonical, then exact
  alias, then the longest alias, ties broken by canonical name. No row-order dependence.
- **Who may write it:** seeded at deploy, extended by a local CLI — never a public editor.
- Used by `TASK-019` for cross-language similarity. `TASK-015` does **not** need it (same-language only,
  `DEC-022`).
- Traces: OQ-006, DEC-025, TASK-019.

## Security Notes

- **New input surface:** `GET /propose?with=…` — repeated query parameters, bounded like the form: at most 20
  selected ingredients, each ≤ `MAX_FIELD` (8192) characters, `400` beyond that. **Sprint 6** adds no write path and no stored data — the three tables of `DES-012`…`DES-014` are not built.
  That sentence is scoped to this sprint and is **not** a property of those decisions.
- **No secret, no auth change, no third-party call** is introduced by `DES-011`…`DES-014`.
- **Cost display (`DES-013`) is advisory:** the prices are hers, not authoritative, and the page says so.
- **Trust model, stated as a fact.** There is **no authentication**; every writer is anonymous.
  `refuse_cross_site_writes` constrains browsers only — it deliberately allows requests carrying no
  `Origin`, so it is a CSRF control, not an access control. Consequently any table whose integrity matters
  is **not writable from the public instance**: `DES-013`/`DES-014` are edited through a local CLI on the
  home machine, or their data is accepted as sample-grade.

## Open Questions

_No pending open question is carried: no sprint artefact holds a `## Open Questions` section, and
`OQ-advisor-2` was resolved by DEC-006._

Resolved this sprint:
- **OQ-004** — ingredients structured into rows (DEC-023).
- **OQ-005** — editable price table in euros (DEC-024).
- **OQ-006** — canonical ingredient vocabulary accepted (DEC-025).

## Inform-tier Decisions

Accepted by the user at design closure (2026-12-11T09:30:08Z). None changes a requirement; all are reversible.

- **One module, not functions on `db`.** `normalise()` and `propose()` live in `app/propose.py` so that
  `TASK-014` and `TASK-019` import them rather than reimplement them.
- **`GET` with repeated query parameters**, not a form `POST`: the proposal is a query, it keeps the state in the
  URL so two tabs agree, and it needs no session.
- **The numbers 25 and 20 are mine.** 25 partial matches listed and 20 selections accepted are engineering
  limits chosen at design time; they carry no requirement, and `REQ-104` records them as the response and
  request bounds respectively.
- **Tables designed now, built later.** `DES-012`…`DES-014` prescribe schema that no sprint-6 task builds; they
  are recorded so `TASK-015` does not assume free-text ingredients are permanent.
- **The CLI write path came from the security pass**, not from the original design brief — a public editor with
  no authentication would be an anonymous one.
