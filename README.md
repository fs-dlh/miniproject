# RecipeBox

A small recipe box for one person, at home, on the home network. No account, no cloud, no Docker on the
machine that keeps the recipes.

## What it does

- **Keep recipes** — title, ingredients, steps. Add, edit, delete.
- **Find them** — search a title or an ingredient; case- and accent-insensitive, in Turkish, French and English.
- **Read them in three languages** — the interface in English, French or Turkish; each recipe keeps its own language.
- **Propose a recipe from what you have** — type the ingredients on hand (one per line); complete matches come
  first, then partial ones with the missing ingredients named.

Server-rendered HTML, no JavaScript: it opens on any phone or tablet in the house.

## Run it

```bash
uv sync                        # Python 3.12 + dependencies
uv run python -m app           # http://localhost:8000
```

Recipes are stored in SQLite at `./data/recipebox.db`. Override with `DATA_DIR` and `DB_FILE`.

## Tests

```bash
uv run pytest                  # 49 passing, 90.8 % coverage (floor 87 %)
bash tests/visual/run.sh       # layout checks in a browser (needs `playwright install chromium`)
```

## Live demo

https://miniproject-v01.gse.streamtex.org — the course deployment: a container on a shared ARM64 host, sample
data only, no authentication by design. It expires with the course.

> The address currently serves the build from 2026-12-11 morning. The reviewed release, **v0.1.4**, is tagged
> and not yet redeployed.

## Where the project stands

| | |
|---|---|
| Latest release | **v0.1.4** |
| Requirements met | 10 of 11 |
| Not verified | `REQ-006` — the home instance itself has **0 of 3** criteria verified; the course demo is not the product |
| Not built yet | cost calculation, cross-language similarity |

Known limits, in plain terms:

- it has never run on the machine it is meant for (the old home PC), only on a laptop and the course host;
- the public demo is writable by anyone, with sample data only;
- search treats `flour` and `farine` as different words — cross-language matching needs an ingredient vocabulary;
- one declared test level (the local container check) was not executed, twice, because Docker credentials
  cannot be unlocked in this environment.

## Built with

Python 3.12 · FastAPI · Jinja2 · SQLite · pytest. One process, one database file, no build step.

## Privacy, licences, secrets

- **AI:** the application uses none. Matching is a rule set over ingredient text; no model, no external call.
- **Personal data:** none collected — no accounts, no analytics, no cookies beyond the interface-language choice.
  Recipes live in a SQLite file under the operator's control.
- **Licences:** no `LICENSE` file is declared yet; dependency licences have not been audited. Add both before
  publishing.
- **Secrets:** `.env` is gitignored and has never been committed. Deployment credentials stay in the operator's
  environment and are read at deploy time, never echoed.

## Documentation

Design notes, requirements, reviews and releases live in `docs/sprints/sprint-NN/`; the current requirements are
`docs/sprints/sprint-06/reqs.md`, and the running plan is `.gse/plan.yaml`.
