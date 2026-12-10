---
gse:
  type: test
  sprint: 1
  branch: main
  status: reviewed
  created: "2026-12-10"
  updated: "2026-12-10T11:06:00Z"
  traces:
    derives_from: [REQ-001, REQ-002, REQ-003, REQ-004]
  provenance:
    source: tests/test_app.py
    adopted: "2026-12-10 — every TST below already existed and passed when recorded; no test was written for this document."
    normalised: "2026-12-10 — converted from a table to the canonical ### TST-NNN + **Validates:** shape so the dashboard and DELIVER's level guardrail can read it. Content unchanged."
---

# Test strategy — Sprint 1 (adopted baseline)

## Test Strategy

One layer only, by design: **integration** tests through `fastapi.testclient.TestClient`, each with an
empty SQLite file in `tmp_path` via `create_app(path)`. No mocking of the database — the "same box from
any device" requirement can only be proven by exercising the real `sqlite3` path.

Unit tests of `clean_recipe` were considered and skipped: the validation rules are one-liners with no
branch a route test does not already reach through HTTP. There is no JavaScript, so no jsdom/browser layer.

- **Rationale:** four user requirements, one component, no client logic — an integration layer covers all
  of them without a second harness.
- **Alternative considered:** unit tests per function plus a browser layer for the visual claims. Rejected
  as duplication; the visual claims were checked manually with screenshots at three viewports.
- **Revisit when:** the UI grows or a regression slips through.
- **CI:** no CI in sprint 1; the suite ran locally and later inside the image build.

## Integration Tests

### TST-001 — saves a Turkish recipe with three ingredients and two steps
- **Level:** integration
- **Validates:** REQ-001
- **File:** `tests/test_app.py::test_saves_a_turkish_recipe_with_three_ingredients_and_two_steps`

### TST-002 — a blank title is refused with a visible message
- **Level:** integration
- **Validates:** REQ-001
- **File:** `tests/test_app.py::test_blank_title_is_refused_with_a_visible_message`

### TST-003 — a recipe needs one ingredient and one step
- **Level:** integration
- **Validates:** REQ-001
- **File:** `tests/test_app.py::test_recipe_needs_one_ingredient_and_one_step`

### TST-004 — editing shows the new title
- **Level:** integration
- **Validates:** REQ-001
- **File:** `tests/test_app.py::test_edit_shows_the_new_title_and_keeps_the_recipe`

### TST-005 — delete asks for confirmation first
- **Level:** integration
- **Validates:** REQ-001
- **File:** `tests/test_app.py::test_delete_asks_for_confirmation_before_removing`

### TST-006 — an unknown recipe answers 404
- **Level:** integration
- **Validates:** REQ-001
- **File:** `tests/test_app.py::test_unknown_recipe_answers_404`

### TST-007 — search is case-insensitive over the title
- **Level:** integration
- **Validates:** REQ-002
- **File:** `tests/test_app.py::test_search_is_case_insensitive_over_the_title`

### TST-008 — search matches ingredients across languages
- **Level:** integration
- **Validates:** REQ-002
- **File:** `tests/test_app.py::test_search_matches_ingredients_and_works_across_languages`

### TST-009 — a search with no match says so
- **Level:** integration
- **Validates:** REQ-002
- **File:** `tests/test_app.py::test_search_without_match_says_so`

### TST-010 — pages are phone first
- **Level:** integration
- **Validates:** REQ-002
- **File:** `tests/test_app.py::test_pages_are_phone_first`
- **Note:** a structural proxy (viewport meta, 44 px rule in the CSS); the layout itself was checked
  manually at 360×640, 768×1024 and 1280×800.

### TST-011 — two devices share one database
- **Level:** integration
- **Validates:** REQ-003
- **File:** `tests/test_app.py::test_two_devices_share_one_database`

### TST-012 — recipes survive a restart
- **Level:** integration
- **Validates:** REQ-003
- **File:** `tests/test_app.py::test_recipes_survive_a_restart`

### TST-013 — switching to French changes the labels
- **Level:** integration
- **Validates:** REQ-004
- **File:** `tests/test_app.py::test_switching_to_french_changes_the_labels`

### TST-014 — switching to Turkish changes the labels
- **Level:** integration
- **Validates:** REQ-004
- **File:** `tests/test_app.py::test_switching_to_turkish_changes_the_labels`

### TST-015 — recipe text is stored and shown as written
- **Level:** integration
- **Validates:** REQ-004
- **File:** `tests/test_app.py::test_recipe_text_is_stored_and_shown_as_written`

### TST-016 — an unknown UI language answers 404
- **Level:** integration
- **Validates:** REQ-004
- **File:** `tests/test_app.py::test_unknown_ui_language_answers_404`

## Test Data

Each test builds its own database in `tmp_path`. No shared fixtures, no external services.
