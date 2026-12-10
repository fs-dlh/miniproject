---
gse:
  type: test
  sprint: 1
  branch: main
  status: reviewed
  created: "2026-12-10"
  updated: "2026-12-10"
  traces:
    derives_from: [REQ-001, REQ-002, REQ-003, REQ-004]
  provenance:
    source: tests/test_app.py
    adopted: "2026-12-10 — every TST below already existed and passed when recorded; no test was written for this document."
---

# Test strategy — Sprint 1 (adopted baseline)

## Pyramid

One layer only, by design: **integration** tests, one process, via `fastapi.testclient.TestClient`.
Each test gets an empty SQLite file in `tmp_path` through `create_app(path)` — the starter's fixture,
unchanged. No mocking of the database: the tests exercise the real `sqlite3` path, which is the only
way the "same box from any device" requirement can be proven at all.

Unit tests of `clean_recipe` were considered and skipped: the validation rules are one-liners with
no branch that a route test does not already reach through HTTP.

There is **no** JavaScript to test, so no jsdom/browser layer. The visual requirements (44 px tap
targets, no horizontal scroll at three viewports) are **not** automated — see GAP-06.

## Tests

| ID | Test | Verifies | Level |
|---|---|---|---|
| TST-001 | `test_saves_a_turkish_recipe_with_three_ingredients_and_two_steps` | REQ-001 | integration |
| TST-002 | `test_blank_title_is_refused_with_a_visible_message` | REQ-001 | integration |
| TST-003 | `test_recipe_needs_one_ingredient_and_one_step` | REQ-001 | integration |
| TST-004 | `test_edit_shows_the_new_title_and_keeps_the_recipe` | REQ-001 | integration |
| TST-005 | `test_delete_asks_for_confirmation_before_removing` | REQ-001 | integration |
| TST-006 | `test_unknown_recipe_answers_404` | REQ-001 | integration |
| TST-007 | `test_search_is_case_insensitive_over_the_title` | REQ-002 | integration |
| TST-008 | `test_search_matches_ingredients_and_works_across_languages` | REQ-002 | integration |
| TST-009 | `test_search_without_match_says_so` | REQ-002 | integration |
| TST-010 | `test_pages_are_phone_first` | REQ-002 (structural proxy) | integration |
| TST-011 | `test_two_devices_share_one_database` | REQ-003 | integration |
| TST-012 | `test_recipes_survive_a_restart` | REQ-003 | integration |
| TST-013 | `test_switching_to_french_changes_the_labels` | REQ-004 | integration |
| TST-014 | `test_switching_to_turkish_changes_the_labels` | REQ-004 | integration |
| TST-015 | `test_recipe_text_is_stored_and_shown_as_written` | REQ-004 | integration |
| TST-016 | `test_unknown_ui_language_answers_404` | REQ-004 | integration |

Run: `uv run pytest` — 16 passed on 2026-12-10.

## Coverage of the requirements

| Requirement | Tests | Status |
|---|---|---|
| REQ-001 Save / edit / delete | TST-001…006 | covered |
| REQ-002 Find and read | TST-007…010 | covered — except the visual claim, which is manual evidence only |
| REQ-003 Same box from any device | TST-011, TST-012 | **partial** — redeploy survival untested (GAP-02) |
| REQ-004 Interface languages | TST-013…016 | covered |

## Deliberate omissions

- **Container behaviour** (build, `/data` mount, memory ceiling) — needs the image; TASK-003.
- **Visual regression** at the three viewports — manual screenshots on 2026-12-10; no automated check.
- **Touch target measurement** — asserted from the stylesheet (`min-height: 44px`), not measured in a browser.
- **Coverage percentage** — `pytest-cov` is not installed; no figure is claimed (TASK-005).
