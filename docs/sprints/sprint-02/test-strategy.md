---
gse:
  type: test
  sprint: 2
  branch: gse/sprint-02/integration
  status: reviewed
  created: "2026-12-10"
  updated: "2026-12-10T10:35:00Z"
  traces:
    derives_from: [PLN-001]
    implements: [REQ-003, REQ-005]
---

# Test strategy — Sprint 2

## Test Strategy

Minimal, per Lightweight mode: two layers, both already running.

| Level | Where | What it proves |
|---|---|---|
| integration (pytest) | `tests/test_app.py`, `tests/test_seed.py` | the routes, the data layer and the seed behave as the requirements say, against a real SQLite file in `tmp_path` |
| e2e (bash + docker) | `tests/e2e/container_check.sh` | the container keeps its data across a restart and a redeploy — the only claims pytest cannot reach |

- **Rationale:** the project is one server-rendered app with four user requirements; a unit layer would
  test functions the integration tests already drive through HTTP, and a browser layer would test a UI
  that has no client-side logic. The one genuine gap — container behaviour — is covered by a script
  instead of a framework, because orchestrating Docker from pytest would add a dependency and a slow,
  environment-sensitive suite for a single check.
- **Alternative considered:** Playwright for the visual claims (44 px tap targets, no horizontal scroll at
  three viewports). Rejected for this sprint: those were verified manually on 2026-12-10 with screenshots,
  and adding a browser dependency for a 6-minute demo is not justified yet. Revisit if the UI grows.
- **Revisit when:** a second UI surface appears, the app gains authentication, or a regression slips
  through the integration layer.
- **CI:** the image build runs `uv run --frozen pytest -q`; a failure stops the deployment. The e2e script
  is manual (it needs a Docker daemon), run before DELIVER and recorded as a TCP.

## Tests declared this sprint

| ID | Test | Level | Validates |
|---|---|---|---|
| TST-017 | `tests/test_seed.py::test_TST_017_…` — an empty database gets the three recipes | integration | REQ-005 c1 |
| TST-018 | `tests/test_seed.py::test_TST_018_…` — seeding twice adds nothing | integration | REQ-005 c2 |
| TST-019 | `tests/test_seed.py::test_TST_019_…` — a non-empty table is never seeded | integration | DEC-004 (not c3 — see RVW-003) |
| TST-020 | `tests/e2e/container_check.sh` — survives restart and redeploy | e2e | REQ-003 c4–c5 |

| TST-021 | `tests/test_seed.py::test_TST_021_…` — `DATA_DIR`/`DB_FILE` resolve two distinct files | integration | REQ-005 c3 |
| TST-022 | `tests/test_seed.py::test_TST_022_…` — `seed.main()` seeds `$DATA_DIR`, then no-ops | integration | REQ-005 c1–c2 |
| TST-023 | `tests/test_app.py::test_TST_023_…` — "içli" finds "İçli köfte" | integration | REQ-002 c1 |
| TST-024 | `tests/test_db.py::test_TST_024_…` — `init()` repairs a stale `search_text` | integration | REQ-002 (RVW-002) |

Carried from sprint 1: TST-001…016 (`tests/test_app.py`). Evidence for this sprint: TCP-001
(`test-reports/container-verification-2026-12-10.md`).

## Test Data

Each pytest test builds its own empty database in `tmp_path` — no shared fixture, no external service.
The e2e script uses a temporary directory mounted at `/data` and deletes it on exit; it never touches
`./data` or the home instance.
