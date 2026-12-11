---
gse:
  type: test
  sprint: 7
  branch: gse/sprint-07/integration
  status: draft
  carried_from: 6
  created: "2026-12-11"
  updated: "2026-12-11"
  traces:
    derives_from: [PLN-005]
    implements: [REQ-102, REQ-103, REQ-104]
    decided_by: [DEC-008, DEC-016, DEC-018, DEC-026]
---

# Test Strategy — Sprint 7 (seeded from sprint 6)

> **Two sections only** — `## Test Strategy` and `
## Sprint 7 — observing the home instance

`REQ-006` is observed **on the machine**, not through `TestClient`. The `e2e container` level was retired
(`DEC-027`); this sprint adds a level of its own, because none of these assertions can run in the repository:

| Level | Harness | What it proves | Where it runs |
|---|---|---|---|
| **e2e home** | `tests/e2e/home_check.sh` | the instance is reachable from another LAN device, runs without Docker, survives a reboot unattended, holds her data, fits the machine | on the machine, by the operator |

### TST-046 — reachable from another device on the LAN

- **Validates:** REQ-006
- **Level:** e2e home
- `home_check.sh reach --url http://<machine>:8000`, run **from her phone or another computer**. A `127.0.0.1`
  or `localhost` target is refused by the script: it proves the server answers itself, not the LAN.

### TST-047 — no Docker in the running path

- **Validates:** REQ-006
- **Level:** e2e home
- The serving process is `uvicorn app.main:app`, and `docker ps` shows no RecipeBox container. A machine without
  Docker passes trivially, which is the point.

### TST-048 — survives a reboot unattended

- **Validates:** REQ-006
- **Level:** e2e home · two phases, like the deploy check
- `boot-pre` asserts `systemctl is-enabled recipebox`; the operator reboots; `boot-post --url …` polls for 200
  within 60 s **without a login**. Two phases because the reboot is an operator action, and the second phase
  cannot be faked from a running shell.

### TST-049 — her recipes, never the samples

- **Validates:** REQ-006
- **Level:** e2e home
- The database exists at the configured path, holds at least one recipe, contains none of the three demo titles,
  and its permissions are `600`. This is the criterion that catches "we ran the seed on the real box".

### TST-050 — fits the machine

- **Validates:** REQ-006 (and REQ-101 c1)
- **Level:** e2e home
- `VmRSS` of the serving process is read on the machine and compared with the 512 MB bound. This replaces
  `TST-020` as REQ-101 c1's live observation (`DEC-027` retired its level); `TCP-008` remains the historical
  x86_64 figure.

**What this level cannot do:** all five are operator-run, so the sprint's evidence is whatever the transcripts
show. That is a weaker guarantee than the pytest suite, and it is stated rather than assumed — the alternative
(asserting the home instance from CI) would require a machine the project does not have.

## Test Data`, carried by `/gse:compound` Step 4.5.
> TST definitions stay in the sprint that wrote them: sprint 6 declared **TST-041…TST-045** (complete-matches-first
> ranking, the closed normalisation rule set, three languages, the bounds, the live foreign-`Origin` probe); their
> specifications and the reason for each are in `docs/sprints/sprint-06/test-strategy.md`. Sprint 5 added
> **TST-038** (the deploy record is checked, not trusted), **TST-039** (the public write path has a bound) and
> **TST-040** (a cross-site page cannot change the instance). The first activity that edits this file sets
> `status: draft`.

**Carry-over corrections and facts, stated rather than silent:**

1. **Two lines of the carried strategy contradicted `TCP-015` and are corrected below.** The sprint-6 strategy said
   the worst-case request "20 × `MAX_FIELD` is refused `400`"; `TCP-015:45-50` records that this shape **cannot
   reach the application** (`httpx` will not build a 164 kB query string, and the server's request-line limit is
   below it), and that `TST-044` was corrected to demand `400` for *more than* 20 selections and for a selection
   *longer than* `MAX_FIELD`. `RVW-113` asked for this correction at sprint 6's fix and it was not applied. The
   wording is repaired here, not invented.
2. **The `e2e container` level has not run in two sprints** (`DEC-018` sprint 5, `DEC-026` sprint 6) — `docker pull`
   fails on the local credential helper. The level stays in the table below as the only one that observes
   restart/redeploy/RSS in the shipped shape; it is unrun, not retired. `TASK-011` owns it and DEC-026 says
   sprint 7 schedules it or retires it.
3. **Two TSTs exist in the tree and are declared nowhere:** `TST-042c` and `TST-044c`
   (`tests/test_propose.py:110,178`) are absent from sprint 6's strategy and from
   `pyproject.toml → [tool.gse] declared_tsts`. `TST-044c` is the test sprint 6's `reqs.md` cites as evidence for
   `REQ-104` c1–c2, which no campaign records. Sprint 7 either declares them or deletes them.

## Test Strategy

Carried from sprint 6 (which carried sprint 5). Four levels, each because a cheaper one cannot observe the claim.

| Level | Harness | What it proves | Where it runs |
|---|---|---|---|
| integration | pytest + `TestClient` | routes, data layer, seed, **policy** rules (incl. TST-038/039/040) | `uv run pytest` — and in the image build, except the three policy tests that read `docs/` |
| e2e container | `tests/e2e/container_check.sh` | data survives restart/redeploy, seed in the shipped shape, RSS ≤ 512 MB | manually, before DELIVER — **did not run in sprints 5 or 6** (DEC-018, DEC-026) |
| e2e visual | `tests/visual/run.sh` | 44 px targets, no horizontal scroll, readability, language switch | manually, before DELIVER — ran at sprint 6's delivery, 68 passed (TCP-017) |
| deploy | `tests/e2e/deploy_check.sh` | the **public, remote** instance answers over HTTPS and keeps a recipe across a redeploy, and refuses a foreign-`Origin` write (`TST-045`) | manually, in two phases, after the deploy |

- **Rationale:** each rung exists because a cheaper one cannot observe the claim. The container check speaks
  plain HTTP to `127.0.0.1`; the deploy check is the only thing that sees an HTTPS origin and a remote host.
  The visual suite cannot run in the image build (no browser), and the deploy check cannot run before a
  deploy exists — so three of the four rungs are operator-triggered by design, and each leaves a TCP.
- **Alternative considered:** folding the deploy assertions into `container_check.sh` behind a `--base` flag.
  Rejected: one script would then need to know about volumes *and* remote TLS, and its failure messages would
  stop being specific ("recipe lost" vs "HTTPS not served"). Two scripts with one job each fail better.
- **Revisit when:** the deploy check needs an API token to trigger the redeploy itself (DEC-007's trigger), or
  a fourth rung appears — at which point the manual gates should become one `make verify` entry point.
- **Tests that do not run in the image build, and why:** `TST-037` and `TST-038` read `docs/`, which
  `.dockerignore` excludes; the visual module needs a browser and its dependency group. **TST-038 is the
  enforcer of a DELIVER contract, so it must run in DELIVER's suite — that is a declared dependency, not an
  accident of what the image excludes.** If a future gate relies on the image alone for that contract, the
  contract is unenforced.
- **The bounds a proposal must satisfy** (`REQ-104`, `TST-044` family): **more than 20 selections** →
  `400`; **one selection longer than `MAX_FIELD`** → `400`; **more than `MAX_FIELD` characters in total after
  splitting** → `400`; at most 25 rows rendered in one shared budget for complete and partial matches alike,
  with the omitted count stated. The 20 × `MAX_FIELD` shape is **not** an acceptance test: it never reaches the
  application (`TCP-015`). The at-cap measurement c1–c2 asks for is **500 ms at `MAX_RECIPES` on the course
  container, max of 5 runs, population and environment recorded** — it has **not** been run and no campaign
  records it.
- **CI — figures as of sprint 6's close.** The image build runs `TEST_CMD` verbatim —
  `uv run --frozen pytest -q --cov-fail-under=87`. At delivery the tree collected 117, **selected 49 and
  deselected 68** by the project's own `-m 'not visual'` (DEC-008): `49 passed`, `334/368 = 90.76 %` coverage
  (re-measured 2026-12-11 at sprint 6's close; `release.md:64-65` quotes the same two figures). In the image build
  (`TCP-016:48`) it reports **44 passed, 3 skipped** — one skip per test that reads `docs/` plus the visual
  module. A deselected test is not a pass (RVW-078). Everything else is manual and named in the release notes.
  **No campaign records the 49-pass run**: the last pytest TCP is `TCP-015` (46 passed, at `c15bcc4`, before the
  fixes). Closing that gap is proposal MU-3 in `compound.md`.

## Test Data

Each pytest test builds its own database in `tmp_path`. The container and visual suites use throwaway
directories and browsers; neither touches `./data`. The deploy check writes exactly one recipe to the **public**
instance and removes it with `clean` after the evidence is recorded — the only test in the project that touches
a real, shared database, which is why it carries a marker title (with a nonce), refuses a host it was not told
to expect, and no longer deletes what it just verified (DEC-016).
