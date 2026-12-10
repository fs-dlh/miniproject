---
gse:
  type: test
  sprint: 5
  branch: gse/sprint-05/integration
  status: draft
  carried_from: 4
  created: "2026-12-10"
  updated: "2026-12-10T15:05:46Z"
  traces:
    derives_from: [PLN-003]
---

# Test strategy — Sprint 5 (seeded)

## Test Strategy

Carried from sprint 3, with **one new level**. Sprint 4's whole subject is deployment, so the pyramid gains
a rung that runs against a host that is not the developer's machine.

| Level | Harness | What it proves | Where it runs |
|---|---|---|---|
| integration | pytest + `TestClient` | routes, data layer, seed, **policy** rules | `uv run pytest` — and in the image build |
| e2e container | `tests/e2e/container_check.sh` | data survives restart/redeploy, seed in the shipped shape, RSS ≤ 512 MB | manually, before DELIVER |
| e2e visual | `tests/visual/run.sh` | 44 px targets, no horizontal scroll, readability, language switch | manually, before DELIVER |
| **deploy** | `tests/e2e/deploy_check.sh` (new) | the **public, remote** instance answers over HTTPS and keeps a recipe across a redeploy | manually, in two phases, after the deploy |

- **Rationale:** each rung exists because a cheaper one cannot observe the claim. The container check speaks
  plain HTTP to `127.0.0.1`; the deploy check is the only thing that sees an HTTPS origin and a remote host.
  The visual suite cannot run in the image build (no browser), and the deploy check cannot run before a
  deploy exists — so three of the four rungs are operator-triggered by design, and each leaves a TCP.
- **Alternative considered:** folding the deploy assertions into `container_check.sh` behind a `--base` flag.
  Rejected: one script would then need to know about volumes *and* remote TLS, and its failure messages would
  stop being specific ("recipe lost" vs "HTTPS not served"). Two scripts with one job each fail better.
- **Revisit when:** the deploy check needs an API token to trigger the redeploy itself (DEC-007's trigger), or
  a fourth rung appears — at which point the manual gates should become one `make verify` entry point.
- **CI:** the image build runs `TEST_CMD` verbatim — `uv run --frozen pytest -q --cov-fail-under=87`. Measured
  with `docker build` on 2026-12-10 (RVW-056): **32 collected, 30 passed, 2 skipped, coverage 90.83 %** — the two
  skips are the visual module and TST-037, which needs `docs/`. Locally the same command gives 31 passed, 1 skipped.
  Everything else is manual and named in the release notes.

### TST-038 — the deploy evidence record is checked, not trusted

- **Level:** integration (policy), no app code involved.
- **Proves:** every **live** deploy record carries all fields DES-009 requires; its phases straddle the
  redeploy (`phase1_at < deploy_after.start < deploy_after.end < phase2_at`); the two containers differ and so
  do the image manifests; both phases exited 0; and the replacement container's own seed line (`Nothing to do`)
  testifies that `/data` survived. A record marked "Superseded by TCP-NNN" is history and is skipped — but if
  **every** record is superseded, the test fails: a claim with no live evidence is what it guards against.
- **Where it runs:** `uv run pytest`, so in the repo checkout and in DELIVER's suite. Skipped inside the image
  build, which excludes `docs/` — the same shape as TST-034 and TST-037.
- **Why (RVW-075):** until this test, "rejected, not downgraded" was prose whose only reader was the actor who
  wrote the record. The test carries its own negative control: it re-runs on a copy whose `phase2_at` predates
  the redeploy and fails if that copy is accepted, so a green run cannot mean "the parser found nothing".

### TST-040 — a cross-site page cannot change this instance

- **Level:** integration (HTTP boundary), `tests/test_origin.py`.
- **Proves:** a state-changing request carrying an `Origin`/`Referer` from another host is refused with 403 and
  changes nothing (create and delete both asserted), while a same-origin request and an **origin-less** one
  still work. The origin-less case is not incidental: `deploy_check.sh` and `curl` send no `Origin`, and the
  deploy check is REQ-103's only verifier.
- **Why (RVW-087):** the demo is public and unauthenticated by decision, so without this any page a visitor
  loads can POST `/recipes/<id>/delete`. Since `/data` persists and `seed.py` refills only a completely empty
  table, deleting one of the three samples is permanent — and every later deploy check then fails on the
  missing title, a permanent false negative against REQ-103.

### TST-039 — the public write path has a bound

- **Level:** integration (policy at the HTTP boundary), `tests/test_limits.py`.
- **Proves:** an anonymous client cannot exhaust the host behind the public instance. Three bounds are
  asserted separately: a field above `MAX_FIELD` (8 KiB) is refused with 400 and not stored; a body above
  `MAX_BODY_BYTES` (32 KiB) is refused with 413 **before** the form is parsed; the store refuses growth past
  `MAX_RECIPES` (default 5000) with 507. Each limit is env-overridable.
- **Why (RVW-077):** `POST /recipes` is unauthenticated, and since DEC-012 `/data` is persistent and shared with
  every learner on a course host — one loop of large posts could fill a disk that is not only this project's.
  Before the volume existed, a redeploy discarded the container layer; now it does not.
- **Deliberately not done:** per-IP rate limiting. Growth is bounded by `MAX_RECIPES × MAX_FIELD` (~40 MB) and a
  single request by `MAX_BODY_BYTES`, so a limiter would add state and failure modes for no additional bound.

## Test Data

Each pytest test builds its own database in `tmp_path`. The container and visual suites use throwaway
directories and browsers; neither touches `./data`. The deploy check writes exactly one recipe to the **public**
instance and deletes it in phase 2 — the only test in the project that touches a real, shared database, which is
why it carries a marker title and a cleanup that runs even on failure.

## Strategy review pass

Auto-triggers checked: domain is `web` (not security-sensitive), sprint budget is 3 (not > 15), no
`--review-strategy` flag. **No trigger fired — the pass is skipped**, as the workflow prescribes for a
three-point sprint. The TST-spec pass likewise (3 new TSTs, none carrying `quality_gap`).
