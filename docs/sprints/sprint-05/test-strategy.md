---
gse:
  type: test
  sprint: 5
  branch: gse/sprint-05/integration
  status: seeded
  carried_from: 4
  created: "2026-12-10"
  updated: "2026-12-10T17:30:00Z"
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

## Test Data

Each pytest test builds its own database in `tmp_path`. The container and visual suites use throwaway
directories and browsers; neither touches `./data`. The deploy check writes exactly one recipe to the **public**
instance and deletes it in phase 2 — the only test in the project that touches a real, shared database, which is
why it carries a marker title and a cleanup that runs even on failure.

## Strategy review pass

Auto-triggers checked: domain is `web` (not security-sensitive), sprint budget is 3 (not > 15), no
`--review-strategy` flag. **No trigger fired — the pass is skipped**, as the workflow prescribes for a
three-point sprint. The TST-spec pass likewise (2 new TSTs, none carrying `quality_gap`).
