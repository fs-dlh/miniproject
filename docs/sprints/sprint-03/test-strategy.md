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
    validates: [REQ-102, REQ-002, REQ-004, REQ-101]
---

# Test strategy — Sprint 3

## Test Strategy

**Three harnesses, one gate each — topology stated rather than implied (RVW-034).**

| Level | Harness | Entry point | In the image build? | What it guards |
|---|---|---|---|---|
| integration | pytest, `TestClient` | `uv run pytest` | **yes** — `TEST_CMD` in the Dockerfile | 25 tests, coverage floor 60 % |
| e2e container | bash + docker | `tests/e2e/container_check.sh` | no (needs a daemon) | data survives restart and redeploy, seed in the shipped shape, RSS ≤ 512 MiB (TST-020) |
| e2e visual | pytest + Playwright | `tests/visual/run.sh` | no (browser + 126 MB cache) | 44 px targets, no horizontal scroll, readability (TST-028…031) |

The image build therefore executes **25 of 45 tests**. `tests/visual/run.sh` is the **pre-DELIVER gate**
for the visual level: it is run by hand before delivery and its output goes into a TCP, so the sprint
leaves evidence rather than a claim. The sprint-2 strategy rejected Playwright as disproportionate for a
six-minute demo; **sprint 3 supersedes that rejection** — the manual screenshots it relied on had missed a
95×29 px control for two sprints.

- **Rationale:** the suite already drives every route through HTTP; what it lacked was a number, a gate,
  and a browser where layout is the claim. `pytest-cov` gives the number, `--cov-fail-under=60` in
  `pyproject.toml` gates the default run and the image build, and Playwright lives in its own dependency
  group so the container stays at 205 MiB.
- **Alternative considered:** measuring coverage in a DELIVER-only script, and checking layout with CSS
  string matches. Both rejected: a number nobody runs drifts, and a string match is exactly what let the
  95×29 px brand link survive — it asserted `min-height: 44px` in the stylesheet instead of a rendered box.
- **Revisit when:** a user-facing page is 0 % covered in the report, or the visual matrix is widened to the
  remaining three routes (`/recipes/{id}/edit`, `/recipes/{id}/delete`, 404) and to `fr`/`tr`.
- **CI:** `uv run --frozen pytest -q` in the image build — 25 tests + coverage floor. The other two
  harnesses are manual, by design, and both are named in the release notes.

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
