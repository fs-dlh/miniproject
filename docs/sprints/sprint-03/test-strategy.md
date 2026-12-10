---
gse:
  type: test
  sprint: 3
  branch: gse/sprint-03/integration
  status: reviewed
  created: "2026-12-10"
  updated: "2026-12-10T12:05:00Z"
  traces:
    derives_from: [PLN-002]
    validates: [REQ-102, REQ-002]
---

# Test strategy — Sprint 3

## Test Strategy

Unchanged from sprint 2 (two levels: integration + a container e2e script). This sprint adds the
**measurement** and the **enforcement** that were missing, not a new layer.

- **Rationale:** the suite already drives every route through HTTP; what it lacked was a number and a
  gate. `pytest-cov` in the dev group gives the number, `--cov-fail-under=60` in `pyproject.toml` makes
  every run enforce it, and the same options run inside the image build — so a coverage regression stops
  a deployment, not just a laptop.
- **Alternative considered:** measuring in a script invoked only at DELIVER. Rejected: a number nobody
  runs on every change drifts silently, and the guardrail would still pass by absence.
- **Revisit when:** the untested areas stop being infrastructure (`app/__main__.py`, container wiring) —
  i.e. if uncovered code becomes business logic.
- **CI:** the image build runs `uv run --frozen pytest -q`, which now carries the coverage gate.

## Integration Tests

### TST-027 — the suite fails below 60 % coverage
- **Level:** policy
- **Validates:** REQ-102
- **File:** `pyproject.toml` → `[tool.pytest.ini_options] addopts` (`--cov-fail-under=60`)
- **Checks:** any `uv run pytest` exits non-zero when total coverage of `app/` + `seed.py` falls under
  60 %. It is a configuration rule rather than a test function — hence level `policy`.

Carried from sprint 2, still running: TST-017…026 (`tests/test_seed.py`, `tests/test_db.py`,
`tests/test_app.py`) and TST-001…016 (sprint 1, `tests/test_app.py`). TST-020 (e2e) stays in
`tests/e2e/container_check.sh`.

## Test Data

Each pytest test builds its own database in `tmp_path`. No shared fixtures, no external services. The
e2e script uses a throwaway directory mounted at `/data`.
