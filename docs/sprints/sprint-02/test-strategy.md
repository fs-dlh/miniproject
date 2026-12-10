---
gse:
  type: test
  sprint: 2
  branch: gse/sprint-02/integration
  status: reviewed
  created: "2026-12-10"
  updated: "2026-12-10T11:05:00Z"
  traces:
    derives_from: [PLN-001]
    implements: [REQ-003, REQ-005, REQ-101]
---

# Test strategy — Sprint 2

## Test Strategy

Minimal, per Lightweight mode: two levels, both running.

- **Rationale:** the project is one server-rendered app with five user requirements; a unit layer would test
  functions the integration tests already drive through HTTP, and a browser layer would test a UI with no
  client-side logic. The one genuine gap — container behaviour — is covered by a script instead of a
  framework, because orchestrating Docker from pytest would add a dependency and a slow, environment-sensitive
  suite for a single check.
- **Alternative considered:** Playwright for the visual claims (44 px tap targets, no horizontal scroll).
  Rejected for this sprint: those were verified manually on 2026-12-10 with screenshots at 360×640, 768×1024
  and 1280×800, and adding a browser dependency for a six-minute demo is not justified yet.
- **Revisit when:** a second UI surface appears, authentication is added, or a regression slips through the
  integration layer.
- **CI:** the image build runs `uv run --frozen pytest -q`; a failure stops the deployment. The e2e script is
  manual (it needs a Docker daemon), run before DELIVER and recorded as a TCP.

## Integration Tests

### TST-017 — an empty database gets the three demo recipes
- **Level:** integration
- **Validates:** REQ-005
- **File:** `tests/test_seed.py::test_TST_017_seed_fills_an_empty_database_with_the_three_recipes`
- **Checks:** the three titles and their languages, and that each recipe's first ingredient and step line
  render on its own page (RVW-011).

### TST-018 — seeding twice adds nothing the second time
- **Level:** integration
- **Validates:** REQ-005
- **File:** `tests/test_seed.py::test_TST_018_seeding_twice_adds_nothing_the_second_time`

### TST-019 — a database with recipes is never seeded
- **Level:** integration
- **Validates:** REQ-005
- **File:** `tests/test_seed.py::test_TST_019_seed_leaves_a_database_with_recipes_alone`
- **Note:** this validates DEC-004, not REQ-005 criterion 3 (RVW-003).

### TST-021 — the course and home instances resolve different files
- **Level:** integration
- **Validates:** REQ-005
- **File:** `tests/test_seed.py::test_TST_021_the_course_and_home_instances_resolve_different_files`

### TST-022 — the seed command writes to the configured database
- **Level:** integration
- **Validates:** REQ-005
- **File:** `tests/test_seed.py::test_TST_022_the_seed_command_writes_to_the_configured_database`

### TST-023 — search folds Turkish capitals
- **Level:** integration
- **Validates:** REQ-002
- **File:** `tests/test_app.py::test_TST_023_search_folds_turkish_capitals`
- **Checks:** "içli" and "İÇLİ" find a recipe titled "İçli köfte"; "YEMEĞİ" finds "Nohut yemeği" (RVW-002).

### TST-024 — init() repairs a stale search index
- **Level:** integration
- **Validates:** REQ-002
- **File:** `tests/test_db.py::test_TST_024_init_repairs_rows_written_with_the_old_fold`

### TST-025 — the seed refuses the home database by default
- **Level:** integration
- **Validates:** REQ-005
- **File:** `tests/test_seed.py::test_TST_025_the_seed_refuses_the_home_database_by_default`
- **Checks:** without `DATA_DIR` and without `--yes`, exit code 2 and no database is created (RVW-006).

### TST-026 — one bad row rolls back the whole seed
- **Level:** integration
- **Validates:** REQ-005
- **File:** `tests/test_seed.py::test_TST_026_one_bad_row_rolls_back_the_whole_seed`

## E2E Tests

### TST-020 — the container keeps its data across a restart and a redeploy
- **Level:** e2e
- **Validates:** REQ-003, REQ-101
- **File:** `tests/e2e/container_check.sh`
- **Checks:** the image builds and reports healthy; `python -m seed` fills an empty `/data` and is
  idempotent; a recipe survives a restart and a new container on the same `/data`; a container with no
  volume loses it (negative control); RSS stays far under 512 MB.
- **Evidence:** TCP-001 (`test-reports/container-verification-2026-12-10.md`).

## Test Data

Each pytest test builds its own empty database in `tmp_path` — no shared fixture, no external service.
The e2e script uses a temporary directory mounted at `/data` and deletes it on exit; it never touches
`./data` or the home instance.
