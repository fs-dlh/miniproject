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
| integration | pytest, `TestClient` | `uv run pytest` | **yes** — `TEST_CMD` in the Dockerfile | 27 tests (incl. policy), coverage floor 87 % |
| e2e container | bash + docker | `tests/e2e/container_check.sh` | no (needs a daemon) | data survives restart and redeploy, seed in the shipped shape, RSS ≤ 512 MiB (TST-020) |
| e2e visual | pytest + Playwright | `tests/visual/run.sh` | no (browser + 126 MB cache) | 68 cases: 44 px targets and no horizontal scroll on 5 routes × 3 languages × 3 viewports (TST-028…031) |

The image build therefore executes **27 of 95 tests**. `tests/visual/run.sh` is the **pre-DELIVER gate**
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
- **CI:** the image build runs `TEST_CMD` verbatim — `uv run --frozen pytest -q --cov-fail-under=87` —
  i.e. **27 tests** (integration + policy) with the floor. The other two harnesses are manual, by design,
  and both are named in the release notes.

## Integration Tests

Carried from sprint 2, still running: TST-017…026 (`tests/test_seed.py`, `tests/test_db.py`,
`tests/test_app.py`) and TST-001…016 (sprint 1, `tests/test_app.py`). TST-020 (e2e) stays in
`tests/e2e/container_check.sh`.

## Policy Tests

### TST-027 — the coverage floor is enforced where the suite runs
- **Level:** policy
- **Validates:** REQ-102
- **File:** `tests/test_policy.py::test_TST_027_the_coverage_floor_is_enforced_where_the_suite_runs`
- **Checks:** `.gse/config.yaml → testing.coverage.minimum` and `Dockerfile ARG TEST_CMD` carry the same
  floor, and the floor is **not** back in the global `addopts` (a subset run cannot meet it).

### TST-032 — Playwright stays out of the runtime and dev groups
- **Level:** policy
- **Validates:** REQ-102
- **File:** `tests/test_policy.py::test_TST_032_playwright_stays_out_of_the_runtime_and_dev_groups`

## E2E Tests

### TST-028 — no horizontal scroll, 3 routes × 3 languages + 2 English-only routes
- **Level:** e2e
- **Validates:** REQ-002
- **File:** `tests/visual/test_layout.py::test_TST_028_no_horizontal_scroll`
- **Checks:** document scrollWidth against the viewport **and** per-element `scrollWidth <= clientWidth + 1`,
  so content clipped by an ancestor is caught, not just content that overflows the page.

### TST-029 — every visible control is at least 44×44 px, same matrix
- **Level:** e2e
- **Validates:** REQ-002
- **File:** `tests/visual/test_layout.py::test_TST_029_tap_targets_are_at_least_44px`
- **Checks:** the rendered bounding box of every visible `a, button, input, select, textarea`. This test
  found the 95×29 px brand link on its first run (TCP-005).

### TST-030 — the recipe page is readable on a phone
- **Level:** e2e
- **Validates:** REQ-002
- **File:** `tests/visual/test_layout.py::test_TST_030_the_recipe_page_is_readable_on_a_phone`
- **Checks:** title, first ingredient and first step are **visible** at 360×640 (`is_visible()`, not a DOM count).

### TST-031 — switching the language keeps the recipe text
- **Level:** e2e
- **Validates:** REQ-004
- **File:** `tests/visual/test_layout.py::test_TST_031_language_switch_keeps_the_recipe_text`
- **Checks:** loads the French recipe (id resolved from the list), captures `h1` and every ingredient, switches
  to Turkish, asserts both are unchanged and the labels became `Malzemeler`/`Adımlar`.

**Running the levels that CI does not run**

```
tests/visual/run.sh                              # 68 visual cases — pre-DELIVER gate
tests/e2e/container_check.sh                     # container gate (needs docker)
```

## Test Data


Each pytest test builds its own database in `tmp_path`. No shared fixtures, no external services. The
e2e script uses a throwaway directory mounted at `/data`.
