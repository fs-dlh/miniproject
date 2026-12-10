---
gse:
  type: requirement
  sprint: 1
  branch: main
  status: approved
  created: "2026-12-10"
  updated: "2026-12-10"
  traces:
    tested_by: [TST-001, TST-002, TST-003, TST-004, TST-005, TST-006, TST-007, TST-008, TST-009, TST-010, TST-011, TST-012, TST-013, TST-014, TST-015, TST-016]
  provenance:
    source: docs/project.md
    adopted: "2026-12-10 — transcribed from the project card, which was written and validated before GSE state existed."
    invented: false
---

# Requirements — Sprint 1 (adopted baseline)

These four requirements are the card's four requirements, restated in the requirement form. Nothing
was added, removed or re-specified: every acceptance criterion below already appears in
`docs/project.md`, and every test already existed in `tests/test_app.py` when they were recorded.
The card is the approval record ("Card validated on day 4").

## REQ-001 — Save a recipe in any language

**Status:** approved · **Priority:** must · **Verified by:** TST-001 … TST-006

A recipe has a title, ingredients (one per line), steps (one per line) and the language it is written
in (Turkish, English, French or other). Title, at least one ingredient and at least one step are
required. A saved recipe can be edited and deleted; delete asks for confirmation first.

- **Given** a title, one ingredient and one step, **when** she saves, **then** the recipe appears in
  the list and keeps its language.
- **Given** a blank title, **when** she saves, **then** the app answers 400 and shows
  "Title is required." on the form, with what she typed still there.
- **Given** no ingredient (or no step), **when** she saves, **then** the app answers 400 with the
  matching message.
- **Given** a saved recipe, **when** she edits the title, **then** the list and the recipe page show
  the new title.
- **Given** a saved recipe, **when** she asks to delete, **then** a confirmation page appears and the
  recipe is deleted only after she confirms.

## REQ-002 — Find, read and use a recipe on a phone or tablet

**Status:** approved · **Priority:** must · **Verified by:** TST-007 … TST-010, TST-014

Search is case-insensitive over title and ingredient text, across languages. Opening a result shows
ingredients and numbered steps in a layout that fits a phone or tablet.

- **Given** "Nohut yemeği" (Turkish) and "Pancakes" (English) saved, **when** she searches "nohut",
  **then** only the Turkish recipe is listed; "panc" lists only the English one.
- **Given** a recipe whose *ingredient* contains the term, **when** she searches it, **then** the
  recipe is found (search covers ingredients, not only titles).
- **Given** no match, **when** she searches, **then** the page says "No recipe matches this search."
- **Given** a recipe page at 360×640, 768×1024 and 1280×800, **then** ingredients and steps are
  visible with no horizontal scroll, and tap targets are at least 44×44 px.

> **Evidence note:** viewport meta, the 44 px rule and a fluid `max-width` are asserted by TST-010;
> the three viewports were checked **manually** in Firefox (screenshots) on 2026-12-10, not by an
> automated visual test. No screenshot test exists — that is a known gap, tracked as GAP-06/06.

## REQ-003 — Use the same box from any device at home

**Status:** approved · **Priority:** must · **Verified by:** TST-011, TST-012

All devices read one SQLite database on the server, with no login. Data lives in
`/data/recipebox.db` (course) or `./data/app.db` (home).

- **Given** a recipe added on the phone, **when** the laptop refreshes, **then** it appears.
- **Given** a recipe deleted on the laptop, **when** the phone refreshes, **then** it is gone.
- **Given** the service restarts, **then** the remaining recipes are still there.
- **Given** the container is redeployed, **then** the recipes are still there. — **UNVERIFIED**

> **Evidence note:** TST-012 proves survival across an app restart (new `create_app` on the same
> file). Survival across a **container redeploy** is not tested and has never been exercised: the
> image has not been built yet. This criterion is open — GAP-02, TASK-003.

## REQ-004 — Use the interface in her languages

**Status:** approved · **Priority:** must · **Verified by:** TST-013, TST-014, TST-015, TST-016

A language selector switches the labels between English, French and Turkish. Each recipe is stored in
the language it is written in and displayed as written; there is no automatic translation.

- **Given** the UI switched to Turkish, **then** the labels for Recipes/Add/Search read
  "Tarifler"/"Ekle"/"Ara" (French: "Recettes"/"Ajouter"/"Rechercher").
- **Given** a French recipe, **when** the UI is Turkish, **then** the recipe text stays French.
- **Given** an unknown language code, **then** the app answers 404.

## Out of scope (unchanged)

Accounts and login, native apps, offline/PWA, photos, import (URL/Instagram/OCR/PDF), shopping list,
meal planner, categories and tags, linked translations, export/sharing, cook mode, analytics. All of
it is backlog; none of it is needed for the demo. Source: `docs/project.md` § Out of scope.
