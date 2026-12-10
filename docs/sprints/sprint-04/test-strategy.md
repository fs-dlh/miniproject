---
gse:
  type: test
  sprint: 4
  branch: gse/sprint-04/integration
  status: reviewed
  created: "2026-12-10"
  updated: "2026-12-10T15:20:00Z"
  traces:
    derives_from: [PLN-003]
    validates: [REQ-101, REQ-102, REQ-103]
    decided_by: [DEC-007]
---

# Test strategy — Sprint 4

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

## Integration Tests

Carried unchanged from sprint 3 — TST-001…019 and TST-021…026 in `tests/test_app.py`, `tests/test_seed.py`,
`tests/test_db.py` (full entries in `docs/sprints/sprint-03/test-strategy.md`). Not re-declared here: they are
not this sprint's work.

**TST-035 and TST-036 are added this sprint** (TASK-006), and **TST-034/TST-037** in the policy section below.
TST-035 and TST-036 are declared here because RVW-058 found them written and unspecced:

### TST-035 — a half-emptied demo is not restored
- **Level:** integration · **Validates:** REQ-005 c2
- **File:** `tests/test_seed.py::test_TST_035_a_half_emptied_demo_is_not_restored`
- **Given** a seeded database with one of the three demo recipes deleted, **when** the seed runs again,
  **then** it adds nothing, the count stays 2, and the deleted title does not return.

### TST-036 — an invalid demo fixture fails loudly
- **Level:** integration · **Validates:** REQ-005 (the seed's write path)
- **File:** `tests/test_seed.py::test_TST_036_an_invalid_demo_fixture_fails_loudly`
- **Given** a fixture with a blank title, **when** the seed runs, **then** it raises with the message key and the
  table stays empty — proving no partial write (RVW-017).

## Policy Tests

### TST-027 — the coverage floor is enforced where the suite runs
- **Level:** policy · **Validates:** REQ-102 c2
- **File:** `tests/test_policy.py::test_TST_027_the_coverage_floor_is_enforced_where_the_suite_runs`
- **Checks:** `.gse/config.yaml → testing.coverage.minimum` and `Dockerfile ARG TEST_CMD` carry the same floor,
  and the floor is **not** in the global `addopts`.

### TST-034 — every declared TST has a test definition
- **Level:** policy · **Validates:** REQ-102 c1
- **File:** `tests/test_policy.py::test_TST_034_every_declared_tst_has_a_test_definition`
- **Checks:** reads `pyproject.toml → [tool.gse] declared_tsts` (which ships with the image) and asserts each
  id is attached to an actual **definition** — a `def test_TST_NNN_…` name, or a comment immediately above a
  `def test_…`, or the header of a `.sh` suite. A comment on its own no longer counts (RVW-055).

### TST-037 — the shipped manifest matches the strategies
- **Level:** policy · **Validates:** REQ-102 c1
- **File:** `tests/test_policy.py::test_TST_037_the_manifest_matches_the_strategies`
- **Checks:** the manifest and `docs/sprints/*/test-strategy.md` declare the same ids. Skips in the image
  build, where `docs/` is excluded — and says so, instead of pretending (RVW-056).

## E2E Tests

### TST-020 — the container keeps its data across a restart and a redeploy
- **Level:** e2e · **Validates:** REQ-003 c4–c5, REQ-101 c1
- **File:** `tests/e2e/container_check.sh` · **Evidence:** TCP-008

### TST-028 … TST-031 — the visual claims, in a browser
- **Level:** e2e · **Validates:** REQ-002 c4, REQ-004
- **File:** `tests/visual/test_layout.py` (68 cases; entries in `docs/sprints/sprint-03/test-strategy.md`)
- **Evidence:** TCP-007

## Deploy Tests

### TST-033 — the public instance is reachable and keeps its data
- **Level:** deploy · **Validates:** REQ-103
- **Status:** written — `tests/e2e/deploy_check.sh` (TASK-010); the `planned` exemption in TST-034 is no longer needed for it
- **File:** `tests/e2e/deploy_check.sh` · **Decision:** DEC-007
- **Evidence so far:** the four refusals pass (non-HTTPS, loopback, private range, missing `PUBLIC_URL`); phases 1–2 need a deployed URL and are recorded in a TCP at delivery.
- **Phase 1 `add`:** asserts `$PUBLIC_URL` answers **200 over HTTPS** and lists the three sample recipes, then
  creates one recipe titled `GSE probe <UTC timestamp>` and prints its id.
- **Phase 2 `verify`:** after the operator redeploys, asserts the marker is still there, then deletes it.
- **Refusals:** aborts before any request if the URL is not `https://` or resolves to a loopback/RFC1918 address
  — the course check must never be pointed at the home instance by a mistyped variable.
- **Evidence:** a TCP at delivery. If the cost Gate cancels the deploy, this level is **not run** and REQ-103 is
  marked `deferred` — the guardrail at DELIVER will ask, and "no deploy" is an answer, not a silent pass.

## Test Data

Each pytest test builds its own database in `tmp_path`. The container and visual suites use throwaway
directories and browsers; neither touches `./data`. The deploy check writes exactly one recipe to the **public**
instance and deletes it in phase 2 — the only test in the project that touches a real, shared database, which is
why it carries a marker title and a cleanup that runs even on failure.

## Strategy review pass

Auto-triggers checked: domain is `web` (not security-sensitive), sprint budget is 3 (not > 15), no
`--review-strategy` flag. **No trigger fired — the pass is skipped**, as the workflow prescribes for a
three-point sprint. The TST-spec pass likewise (2 new TSTs, none carrying `quality_gap`).
