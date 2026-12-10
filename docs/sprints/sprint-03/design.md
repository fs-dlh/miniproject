---
gse:
  type: design
  sprint: 3
  branch: gse/sprint-03/integration
  status: approved
  carried_from: 2
  created: "2026-12-10"
  updated: "2026-12-10T13:00:00Z"
  traces:
    derives_from: [TASK-005, TASK-007]
    implements: [REQ-002, REQ-004, REQ-101, REQ-102]
    decided_by: [DEC-005]
  provenance:
    note: "Sprint 2's design.md is frozen (plan.yaml completed), so the carried overview is restated here with its two known-wrong statements corrected (RVW-042). Architecture, data model and shared state are unchanged — see docs/sprints/sprint-02/design.md."
---

# Design — Sprint 3 (carried overview + this sprint's structure)

## What changed since sprint 2

Two structural facts were missing from the frozen overview, and one of its claims was false:

| Sprint-2 overview said | Reality (measured 2026-12-10) |
|---|---|
| `app/static/style.css` delivers "44 px tap targets" | **false until this sprint** — the header brand link rendered **95×29 px**; it was the only control under 44 px, and nothing measured it (TCP-005) |
| (no test topology at all) | three harnesses, one gate each — see below |
| (no coverage figure) | 90.39 % measured, floor 87 % enforced by the image build |

## Test Topology (authoritative)

| Level | Harness | Entry point | Runs in the image build? | Tests | Guards |
|---|---|---|---|---|---|
| integration | pytest + `TestClient` | `uv run pytest` | **yes** (`TEST_CMD`) | 27 | routes, data layer, seed, **policy** rules |
| e2e container | bash + docker | `tests/e2e/container_check.sh` | no | 4 assertions | data survives restart/redeploy, seed in the shipped shape, **RSS ≤ 512 MiB** |
| e2e visual | pytest + Playwright | `tests/visual/run.sh` | no | 68 cases | 44 px targets, no horizontal scroll (document *and* per-element), readability, language switch |

`addopts` carries `--cov=…` for reporting and `-m 'not visual'` for selection; the **floor** lives in
`Dockerfile ARG TEST_CMD` and in `.gse/config.yaml → testing.coverage.minimum`, and `TST-027` asserts the
two agree and that the floor is not back in the global options (RVW-039/040/045).

Playwright sits in its own dependency group; `TST-032` fails if it ever appears in `runtime` or `dev`, so
the image cannot silently grow a browser.

## Design decisions this sprint

**DES-004 — A browser harness, in its own dependency group, excluded from the default selection.**
The visual claims of REQ-002 cannot be verified without a layout engine. Consequence: the container stays
at ~205 MiB, and the visual suite is a manual pre-DELIVER gate whose output must land in a TCP — it is
not, and cannot be, part of the image build.

**DES-005 — One coverage floor, owned by config, enforced by the deployment.**
`--cov-fail-under` moved out of the global `addopts` (a subset run cannot meet a whole-suite threshold and
failed for the wrong reason) into the two places that run the whole suite. Consequence: a plain local
`uv run pytest` reports coverage without gating it; the canonical run and the image build gate it.

## Unchanged (see sprint 2 for detail)

Architecture Overview, Component Diagram, Interface Contracts, Data Model and Shared State are unchanged
by this sprint; the seed, the routes and the schema are exactly as `docs/sprints/sprint-02/design.md`
describes them, except that `app/db.py` now also exposes `fold`, `reindex`, `count_recipes` and
`add_recipes` (sprint 2's fix pass).
