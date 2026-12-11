---
gse:
  type: design
  sprint: 7
  branch: gse/sprint-07/integration
  status: approved
  carried_from: 6
  created: "2026-12-11"
  updated: "2026-12-11"
  traces:
    derives_from: [PLN-005, TASK-015]
    implements: [REQ-007, REQ-104, REQ-103]
    decided_by: [DEC-021, DEC-022, DEC-023, DEC-024, DEC-025]
  provenance:
    note: "System overview only, carried by /gse:compound Step 4.5 from sprint 6 (which carried sprints 2–5). No DES- decision is carried: DES-011…DES-014 belong to sprint 6 and stay in docs/sprints/sprint-06/design.md. Two carry-over corrections were applied, stated below rather than silent."
    carry_over_corrections:
      - "app/propose.py added to the Component Diagram and to the dependency sentence. RVW-110's remedy ('update the overview in the same sprint') was not applied in sprint 6: the module shipped and the diagram and the dependency line still named only main, validation, db, text, i18n, settings."
      - "GET /propose added to the HTTP route contract. Sprint 6 shipped the route; the carried Interface Contracts table did not list it, so the overview described a system one route smaller than the one running."
---

# Design — Sprint 7 (carried system overview)

> **Six overview sections only.** They describe the whole current system and are updated in place; the latest
> design.md is therefore always complete. **DES- decisions are per sprint and not carried** — sprint 6's are
> `DES-011` (the proposal is computed from what is stored), `DES-012` (ingredients become rows, built in TASK-016's
> sprint), `DES-013` (prices are hers, in euros, never stored as totals) and `DES-014` (a canonical ingredient with
> per-language aliases), in `docs/sprints/sprint-06/design.md`, with the security amendments to `DEC-014/024/025`
> in `.gse/decisions.md`. No pending open question is carried.

## Architecture Overview

_Carried over; last changed in sprint 6 (one new read-only page; no new state, no new dependency)._

One long-lived Python process serves server-rendered HTML and owns the only state there is: a single SQLite
file. A one-shot command (`python -m seed`) writes that same file; it is not loaded by the server, and since
sprint 5 it also runs as the course deployment's post-deployment step — the deployment may seed, the home
instance never does (DEC-004 amendment, DEC-012). There is no client-side JavaScript, no second service, no
external API. Phones and tablets on the home network open the same URL and read the same file; the public course
instance runs the same image against a different database file.

```
browser ──HTTP──> uvicorn ──> FastAPI (2 middlewares) ──> routes ──> Jinja templates ──> HTML
                                    │                      │
                                    │                      ├──> app/db.py ──> SQLite file
                                    │                      └──> app/propose.py (pure: normalise · propose)
                                    └── refuse cross-site writes (403) · refuse oversized bodies (413)
```

Two deployment shapes, one codebase:

| Shape | Server | Data | Exposure | Deployment configuration |
|---|---|---|---|---|
| Course | one ARM64 container built **on** the course host, uvicorn, port 8000 | `/data/recipebox.db`, persistent volume mounted at `/data` | public URL, sample data only | `deploy/coolify.json` (versioned) + `deploy/check_live_config.py` (drift check), both since sprint 5 (DEC-017) |
| Home | native on x86_64, `uv sync` + one uvicorn worker, old 1 GB Linux box, no Docker | `./data/app.db` | LAN only, real recipes | none — `DATA_DIR`/`DB_FILE` and a systemd unit (TASK-004, not yet built) |

## Component Diagram

_Carried over; `app/validation.py` added in sprint 4, the two middlewares and the `deploy/` pair in sprint 5,
`app/propose.py` in sprint 6 (added to this diagram at sprint 7's carry-over — see the provenance note)._

```mermaid
flowchart TB
    Browser["Phone / tablet / laptop<br/>no JavaScript"]
    subgraph Process["one uvicorn process (long-lived)"]
        MW["2 HTTP middlewares<br/>origin check (403) · body-size cap (413)"]
        Routes["app/main.py<br/>routes"]
        Valid["app/validation.py<br/>clean_recipe · MAX_TITLE · MAX_FIELD"]
        Propose["app/propose.py<br/>normalise · propose · MAX_SELECTIONS · MAX_SHOWN · READ_LIMIT<br/>(pure, no I/O)"]
        Templates["app/templates/*.html<br/>Jinja views"]
        Labels["app/i18n.py<br/>UI labels (en/fr/tr)"]
        Data["app/db.py<br/>schema · queries · fold · reindex · ingredients_index"]
        Text["app/text.py<br/>fold · lines()"]
    end
    Settings["app/settings.py<br/>PORT · HOST · DATA_DIR · DB_FILE · MAX_RECIPES · MAX_BODY_BYTES"]
    Seed["seed.py — one-shot command<br/>(also the course post-deploy step)"]
    DB[("SQLite file<br/>/data/recipebox.db or ./data/app.db")]
    Cfgs["deploy/coolify.json<br/>deploy/check_live_config.py"]

    Browser -- "GET / POST forms" --> MW
    MW --> Routes
    Routes --> Valid
    Routes --> Propose
    Routes --> Templates
    Routes --> Labels
    Routes --> Data
    Templates --> Labels
    Valid --> Text
    Propose --> Text
    Data --> Text
    Data --> DB
    Seed --> Data
    Settings -.-> Routes
    Settings -.-> Data
    Settings -.-> Seed
    Cfgs -.-> DB
```

**Dependency direction is one-way:** `main → validation → text`, `main → db → text`, `main → propose → text`,
`main → i18n`, `seed → validation`, `seed → db`. No cycles; `i18n` and `text` depend on nothing. `app/propose.py`
imports only `app.text.fold` — it must not import `db` (RVW-110 moved `fold` to the leaf module for exactly that
reason). `app/validation.py` exists so `seed.py` can validate without importing `app.main` (which builds the app,
and a database, at import time).

## Interface Contracts

_Carried over; the HTTP table gained two failure modes in sprint 5, `GET /propose` in sprint 6, and the deploy
contract in sprint 5._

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
| `GET /propose` | `?with=` repeated; each value split on newlines, blanks and duplicates-after-`normalise` dropped | 200, proposal page: complete matches first, then partials with the missing original lines, at most 25 rendered with the remainder stated (REQ-007, REQ-104) | **400** when the *selections* exceed 20, one selection exceeds `MAX_FIELD`, or the selections exceed `MAX_FIELD` in total |
| `GET /lang/{code}` | `code ∈ {en, fr, tr}` | 303 + `Set-Cookie: lang` | 404 |

**Cross-cutting, applied before any route (sprint 5):**

| Middleware | Rule | Response |
|---|---|---|
| origin check (RVW-087, TST-040) | a `POST`/`PUT`/`PATCH`/`DELETE` whose `Origin` (or `Referer`) host differs from the `Host` header is refused. A request with **neither** header is allowed on purpose — `curl` and `deploy_check.sh` send none, and a browser sends `Origin` on cross-site POSTs | `403` "Cross-site request refused." |
| body-size cap (RVW-077, TST-039) | a declared `Content-Length` above `MAX_BODY_BYTES` (32768) is refused **before** the form is parsed | `413` "Request body too large." |

`language ∈ {tr, en, fr, other}`; anything else is stored as `other` rather than rejected — a tampered select is
not a user error worth a 400. Field bounds: title ≤ 200 characters, ingredients and steps ≤ `MAX_FIELD` (8192).

**`GET /propose` is outside both middlewares, and where that leaves it is stated, not implied:** the body cap
reads `Content-Length` (absent on a GET) and the origin guard covers writes only. What bounds this route is the
server's request-line limit, the 20/`MAX_FIELD` refusals above, and the read budget `READ_LIMIT` (2 000 rows,
`app/propose.py:28`). **Known bound on correctness:** `READ_LIMIT` is below `MAX_RECIPES`, so above 2 000
matching rows the page is silently incomplete and the "and N more" figure counts only the rows read — a defect
of the implementation against `REQ-007` c3, recorded in `compound.md` (Axe 1, *Technical Debt*), not a property
this overview should be read as endorsing.

### `app/db.py`

| Function | Inputs | Returns | Errors |
|---|---|---|---|
| `init(path)` | DB path | `None` (creates the table, then `reindex`) | `sqlite3.OperationalError` if the directory is unwritable |
| `fold(text)` | any text | case-folded, combining marks dropped (`İÇLİ` → `icli`) — re-exported from `app/text.py` | — |
| `reindex(path)` | DB path | number of rows repaired | — |
| `list_recipes(path, query="")` | path, search term | `list[dict]`, newest first; filtered when `query` is non-empty | — (an empty result is a list, not an error) |
| `get_recipe(path, id)` | path, int id | `dict` or `None` | — |
| `count_recipes(path)` | path | row count — the number the write bound checks | — |
| `ingredients_index(path, terms, limit)` | path, normalised terms, read budget | `list[dict]` with title + ingredients only (never `steps`), newest first, SQL-prefiltered | — (an empty list when no term is given) |
| `add_recipe(path, title, ingredients, steps, language)` | validated fields | the stored `dict` | — (validation happens before the call) |
| `add_recipe_within_cap(path, cap, …)` | validated fields, cap | the stored `dict`, or `None` when the store is at the cap — **one** `INSERT … WHERE (SELECT COUNT(*)) < cap`, no count-then-insert race (RVW-111) | — |
| `add_recipes(path, recipes, only_if_empty=False)` | list of dicts | rows inserted | — (one transaction: all or nothing) |
| `update_recipe(path, id, …)` | path, id, fields | `dict` or `None` when the id is gone | — |
| `delete_recipe(path, id)` | path, id | `bool` (whether a row was removed) | — |
| `has_recipes(path)` | path | `bool` — the empty state must not be inferred from a filtered read (RVW-102) | — |

Every function opens and closes its own short connection — safe with FastAPI's thread pool, no shared
transaction state. All SQL is parameterised; no string interpolation of user input anywhere.

### `app/propose.py` (sprint 6)

| Function | Inputs | Returns | Errors |
|---|---|---|---|
| `normalise(line)` | one ingredient line | the closed rule set of `REQ-007` c6: case-fold and de-accent, strip a leading quantity, strip a leading unit from the closed `UNITS` set, strip a leading article/quantifier from the closed `ARTICLES` set, singularise every token (`-oes → -o`, `-ies → -y`), drop trailing punctuation | — |
| `matches(one, other)` | two normalised strings | `bool` — symmetric word-boundary containment (`egg` matches `2 eggs` and `2 eggs` matches `egg`) | — |
| `propose(recipes, selected)` | stored rows, her raw selections | `list[dict]` in one total order: complete matches (ingredient count **descending**, then title), then partials (used descending, missing ascending, then title); each carries `used` and the **original** missing lines | — (no match is an empty list) |

Pure: no I/O, no database, no settings. `TASK-014` and `TASK-019` import `normalise` from here rather than
reimplementing it (DEC-021).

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

### Deploy verifier (`tests/e2e/deploy_check.sh`, TST-033, amended by DEC-016, extended in sprint 6)

```
PUBLIC_URL=https://… EXPECTED_HOST=…            tests/e2e/deploy_check.sh add    → prints MARKER_ID=… and MARKER=…
PUBLIC_URL=https://… MARKER_ID=… MARKER=… …     tests/e2e/deploy_check.sh verify → exit 0 only if that exact marker is there
PUBLIC_URL=https://… MARKER_ID=… MARKER=… …     tests/e2e/deploy_check.sh clean  → removes the marker, identity-checked
```

It refuses a non-HTTPS URL, a non-globally-routable host, and a host that does not match `EXPECTED_HOST`; the
marker title carries an unguessable nonce; `verify` asserts and does not delete; every phase prints its own
clock (`PHASE_AT=`). Since sprint 6 the `add` phase also probes a write with a foreign `Origin`, which must answer
**403** (`TST-045`; a 404 means the request reached the route, i.e. a build without the cross-site guard). The
**record** of the run is the operator's job (DES-010, sprint 5), and `TST-038` parses it.

## Data Model

**No sprint has added a table since sprint 2.** The three below are designed and approved but not built
(`DES-012`…`DES-014`, sprint 6); each lands in the sprint named beside it.

| Table | Purpose | Built in |
|---|---|---|
| `recipe_ingredients(recipe_id, name, quantity, unit)` | quantities as data, for costing | `TASK-016` |
| `ingredient_prices(name, unit, price_cents, currency = EUR)` | her prices, no stored totals | `TASK-016` |
| `ingredients` + `ingredient_aliases` | cross-language matching | `TASK-019` |

**Write access:** all three are read-only on the public instance. They are edited by a local CLI on the home
machine — with no authentication anywhere, a public editor would be an anonymous one by construction.

_Carried over unchanged since sprint 2 (no schema change in sprints 3–6)._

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

_The marker row and the deploy record are sprint 4–5 additions; sprint 6 added no application state._

| Name | Scope (components) | Mechanism | Rationale | Traces |
|---|---|---|---|---|
| `recipes` (the whole table) | every page, every device | the single SQLite file on the server — a **persistent volume** at `/data` on the course host since sprint 5 | the requirement that makes this a server app at all: one box, many screens | REQ-003 |
| `ui_language` | every page | `lang` cookie, `httponly`, `samesite=lax`, set by `GET /lang/{code}` | the labels must stay switched while she moves between list, recipe and form | REQ-004 |
| `search_query` | list page only | URL query parameter `q` | deliberately *not* stored: a refresh keeps the search, a new tab starts clean, and no session state exists to leak | REQ-002 |
| the proposal selection | the proposal page only | URL query parameter `with=` (repeated) | **not** stored, by design: two tabs cannot disagree and nothing survives the request (DES-011) | REQ-007 |
| the marker row | the public instance, deploy phase 1 → 2 | a row in `/data/recipebox.db` titled `GSE probe <ts> <nonce>` | the only object that can prove data survived a container replacement; `clean` removes it after the record is written | REQ-103 (TST-033) |
| the deploy record | one sprint's TCP | a Markdown table in `docs/sprints/sprint-NN/test-reports/deploy-*.md`, parsed by `TST-038` | the evidence contract (DES-009/010, sprint 5) — fields, not prose, so a parser can reject it | REQ-103, REQ-101 |

**No client-side state exists** — there is no JavaScript, so no store, no context, no local storage. The only
per-user state is the language cookie.

## Technology Choices

_Carried over; sprint 5 added no runtime dependency — it added deployment configuration, and sprint 6 added none
either (the proposal page is a pure module over the same database)._

| Area | Choice | Rationale | Alternatives Considered |
|---|---|---|---|
| Web framework | FastAPI + Jinja2, server-rendered | every requirement is a form POST plus a query; no client framework to build or ship | React/Express (DEC-001) |
| Storage | SQLite via stdlib `sqlite3` | embedded, one file, survives restarts; the dataset is a few hundred KB | server DB (rejected: one user) |
| Search | `search_text` + `instr()`, folded in Python | SQLite folds ASCII only; Turkish `ğ/ı` and French accents need Python folding | `LIKE`/`lower()` (DEC-002) |
| Ingredient matching | a closed normalisation rule set in `app/propose.py`, symmetric word-boundary containment | deterministic, testable, and shared by `TASK-014`/`TASK-019` instead of reimplemented three times | fuzzy/edit-distance matching (rejected: unexplainable results); an open unit list (rejected: guesses, RVW-107/117) |
| API surface | HTTP routes only, no `/api/` | nothing in the browser calls them | unused JSON routes (DEC-003) |
| Server | uvicorn, one worker | one small app, one SQLite writer; gunicorn/waitress only add moving parts | — |
| Course deployment | Docker image built on the ARM64 host + Coolify (volume, post-deploy command) | the environment builds what it runs; no cross-build, no multi-arch manifest | cross-build (DEC-005) |
| Deployment configuration | versioned `deploy/coolify.json` + a drift checker | configuration a rebuild depends on must be reviewable and checkable | documenting it in a TCP only (DEC-017) |
| Test gating | pytest + `--cov-fail-under=87` in the image build; visual suite in its own dependency group | one coverage floor, enforced where the whole suite runs | floor in global `addopts` (DES-005) |

## This sprint's design — the home runtime

No application component is added. What sprint 7 designs is the **runtime that outlives a reboot**, on a 1 GB
machine nobody administers, which is what `REQ-006` c3 now asks for.

| Component | Responsibility | Files |
|---|---|---|
| *unchanged app* | `uvicorn app.main:app`, `DATA_DIR` → her database | `app/` |
| **systemd unit** `recipebox.service` | start at boot, restart on failure, run unprivileged | `deploy/home/recipebox.service` |
| **install script** | put code, unit and data in place, idempotently | `deploy/home/install.sh` |

### DES-015 — A system-level `systemd` unit, a dedicated unprivileged user, `Restart=on-failure`

- `ExecStart` runs `uvicorn` from the project's `uv` environment with `--host 0.0.0.0 --port 8000`;
  `WorkingDirectory` is the install directory; `Environment=DATA_DIR=/var/lib/recipebox`.
- The unit runs as user `recipebox` (created by the script), not as her login user and not as root: the service
  listens on the LAN, so it must not carry an administrator's privileges.
- `Restart=on-failure`, `RestartSec=5`, `WantedBy=multi-user.target`, and the script runs `systemctl enable
  recipebox` — that `enable` is exactly the observable `REQ-006` c3 names.
- **Excluded:** `docker` (refused by the card), `cron @reboot` (no restart on crash), `nohup`/screen (dies with
  the session), a root unit (a LAN service should not run as root).

### DES-016 — The install is a committed, idempotent script, not a list of manual commands

- `deploy/home/install.sh` creates the user and directories, copies the unit, installs the environment, enables
  and starts the service, and prints the URL. Running it twice changes nothing.
- Rationale: `REQ-006` c1–c4 are observed *on that machine*, and a manual procedure cannot be re-run to check
  whether it was done. The script is also the artefact a reviewer reads.
- **Excluded:** a checklist in `docs/` — it is untestable and drifts; and a `Makefile` target that assumes an
  already-provisioned host.

## Security Notes

Design-level pass, run **inline** (session length, not spawn availability) — so the same reader wrote and
audited it; said here rather than implied.

- **The service is unauthenticated on the LAN.** Accepted by the card (`REQ-103` note): home network, sample-free
  personal data, no accounts. It binds `0.0.0.0`, so any device on that network reaches it — the accepted risk,
  restated where the decision is made rather than buried.
- **Unprivileged user, hardened unit.** `recipebox` owns the data directory only; the unit carries
  `NoNewPrivileges=yes`, `PrivateTmp=yes`, `ProtectSystem=strict` with `ReadWritePaths=/var/lib/recipebox`, so a
  compromise cannot write outside the data directory.
- **Data permissions:** `install.sh` sets the data directory `0700` and the database `0600`, owned by `recipebox`.
- **No secret in this design.** The unit file contains no token, no key; the deploy credentials remain in the
  operator's environment for the course host only.
- **Supply chain:** no new runtime dependency — the service runs the same `uv` environment the tests run.

## Open Questions

_None pending. The three questions of sprint 6 were resolved there (`OQ-004` → `DEC-023`, `OQ-005` → `DEC-024`,
`OQ-006` → `DEC-025`) and are not carried; `OQ-advisor-2` was resolved by `DEC-006`. Their resolutions are the
DEC ids; the questions stay in `docs/sprints/sprint-06/design.md`._

## Inform-tier Decisions

Accepted by the user at design closure (2026-12-11T10:55:22Z).

- Data lives in `/var/lib/recipebox`, not in her home directory: one owner for the service and one place a
  backup can be pointed at.
- Port `8000` and the unit name `recipebox`, matching what `REQ-006` c3 observes.
- `RestartSec=5` — long enough not to thrash on a failing start, short enough to be back before a reboot check
  gives up (60 s).
- The install script prints the URL on success, because the operator is standing at the machine and that is the
  one fact she needs to type into her phone.
- Unit hardening directives were added by the (inline) security pass rather than chosen up front; they are
  recorded here so their origin is not lost.
