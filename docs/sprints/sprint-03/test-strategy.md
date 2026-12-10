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

### TST-028 — no horizontal scroll at three viewports
- **Level:** e2e (visual)
- **Validates:** REQ-002
- **File:** `tests/visual/test_layout.py::test_no_horizontal_scroll`
- **Checks:** on `/`, `/recipes/1` and `/new`, at 360×640, 768×1024 and 1280×800: `scrollWidth <= innerWidth + 1`.

### TST-029 — every visible control is at least 44×44 px
- **Level:** e2e (visual)
- **Validates:** REQ-002
- **File:** `tests/visual/test_layout.py::test_tap_targets_are_at_least_44px`
- **Checks:** the same three pages at the same three viewports; fetches every visible `a, button, input, select, textarea` bounding box. **This test found a real defect on first run** — the brand link measured 95×29 px; `.brand` now has `min-height: 44px`.

### TST-030 — the recipe page is readable on a phone
- **Level:** e2e (visual)
- **Validates:** REQ-002
- **File:** `tests/visual/test_layout.py::test_recipe_page_shows_ingredients_and_numbered_steps`
- **Checks:** at 360×640, the title, at least one ingredient and at least one numbered step are rendered and visible.

### TST-031 — switching the language keeps the recipe text
- **Level:** e2e (visual)
- **Validates:** REQ-004
- **File:** `tests/visual/test_layout.py::test_language_switch_changes_labels_without_reloading_the_recipe_text`

**Running the visual suite**

```
uv run --group visual playwright install chromium   # once
uv run --group visual pytest -m visual --no-cov     # 20 tests
```

`--no-cov` is required: a subset run cannot meet the 60 % gate that the full suite enforces, and the
gate is about the whole suite, not this slice.

Carried from sprint 2, still running: TST-017…026 (`tests/test_seed.py`, `tests/test_db.py`,
`tests/test_app.py`) and TST-001…016 (sprint 1, `tests/test_app.py`). TST-020 (e2e) stays in
`tests/e2e/container_check.sh`.

## Test Data

Each pytest test builds its own database in `tmp_path`. No shared fixtures, no external services. The
e2e script uses a throwaway directory mounted at `/data`.
