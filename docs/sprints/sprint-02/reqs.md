---
gse:
  type: requirement
  sprint: 2
  branch: gse/sprint-02/integration
  status: approved
  carried_from: 1
  created: "2026-12-10"
  updated: "2026-12-10T10:09:05Z"
  elicitation_summary: "The card (docs/project.md) already states the four requirements in full; no new feature was elicited. The only open need was whether the demo's sample data is a requirement or a deployment detail — resolved: it is a requirement (REQ-005), because 'the demo opens on an empty list' is a visible failure of the product, not of the plumbing."
  traces:
    derives_from: [PLN-001]
    decided_by: [DEC-001, DEC-002]
    tested_by: [TST-020, TST-023, TST-024, TST-021, TST-022, TST-001, TST-002, TST-003, TST-004, TST-005, TST-006, TST-007, TST-008, TST-009, TST-010, TST-011, TST-012, TST-013, TST-014, TST-015, TST-016, TST-017, TST-018, TST-019]
---

# Requirements — Sprint 2

Carried from sprint 1 (`docs/sprints/sprint-01/reqs.md`) and converted to the canonical per-requirement
template. IDs, wording and acceptance criteria are unchanged except where `**Changed:**` says otherwise.
Feature slugs are new: the sprint-1 file carried none.

## Functional Requirements

### REQ-001 — Save a recipe in any language
- **Feature:** recipe-crud
- **Status:** approved
- **Since:** sprint 1
- **Changed:** —
- **Type:** functional
- **Actor:** the cook (one user, at home)
- **Capability:** keep a recipe with a title, ingredients, steps and the language it is written in; edit it; delete it after a confirmation
- **Rationale:** her recipes are scattered across notebooks, chats and screenshots; one place has to hold them
- **Priority:** Must
- **Acceptance Criteria:**
  1. Given a title, one ingredient and one step, when she saves, then the recipe is listed and keeps its language (Turkish, English, French or other).
  2. Given a blank title, when she saves, then the app answers 400 and shows "Title is required." with what she typed still in the form.
  3. Given no ingredient (or no step), when she saves, then the app answers 400 with the matching message.
  4. Given a saved recipe, when she edits the title, then the list and the recipe page show the new title.
  5. Given a saved recipe, when she asks to delete, then a confirmation page appears and the recipe is deleted only after she confirms.
- **Traces:** derives_from (docs/project.md § Requirements) | tested_by (TST-001, TST-002, TST-003, TST-004, TST-005, TST-006) | supersedes (—) | superseded_by (—)

### REQ-002 — Find, read and use a recipe on a phone or tablet
- **Feature:** find-and-read
- **Status:** approved
- **Since:** sprint 1
- **Changed:** —
- **Type:** functional
- **Actor:** the cook, in the kitchen
- **Capability:** find a recipe by title or by an ingredient, case-insensitively and across languages, and read it on a phone or tablet
- **Rationale:** she cooks most days and cannot search paper or chats
- **Priority:** Must
- **Acceptance Criteria:**
  1. Given "Nohut yemeği" (Turkish) and "Pancakes" (English) saved, when she searches "nohut", then only the Turkish recipe is listed.
  2. Given a term that appears only in an ingredient, when she searches it, then the recipe is found.
  3. Given no match, when she searches, then the page says "No recipe matches this search."
  4. Given a recipe page at 360×640, 768×1024 and 1280×800, then ingredients and steps are visible with no horizontal scroll, and tap targets are at least 44×44 px.
- **Traces:** derives_from (docs/project.md § Requirements) | tested_by (TST-007, TST-008, TST-009, TST-010, TST-023, TST-024) | supersedes (—) | superseded_by (—)

### REQ-003 — Use the same box from any device at home
- **Feature:** shared-store
- **Status:** approved
- **Since:** sprint 1
- **Changed:** sprint 2 — the redeploy criterion restated as a checkable step (stop and start the container on the same `/data`; then redeploy); it was "UNVERIFIED" prose before
- **Type:** functional
- **Actor:** the cook, moving between phone and tablet
- **Capability:** every device at home reads the same recipes, with no account
- **Rationale:** a recipe saved on the phone has to be readable on the tablet in the kitchen
- **Priority:** Must
- **Acceptance Criteria:**
  1. Given a recipe added on the phone, when the laptop refreshes, then it appears.
  2. Given a recipe deleted on the laptop, when the phone refreshes, then it is gone.
  3. Given the service restarts, then the remaining recipes are still there.
  4. Given the container is stopped and started again on the same `/data`, then the recipes are still there.
  5. Given the app is redeployed (new image, same `/data`), then the recipes are still there.
- **Traces:** derives_from (docs/project.md § Requirements, § Technology) | tested_by (TST-011, TST-012, TST-020) | supersedes (—) | superseded_by (—)
- **Note:** criterion 3 is TST-012 (app restart). Criteria 4 and 5 were verified on 2026-12-10 by TST-020 (`tests/e2e/container_check.sh`) — see evidence TCP-001.

### REQ-004 — Use the interface in her languages
- **Feature:** ui-languages
- **Status:** approved
- **Since:** sprint 1
- **Changed:** —
- **Type:** functional
- **Actor:** the cook (Turkish, English, French)
- **Capability:** switch the interface labels between the three languages while each recipe stays in the language it was written in
- **Rationale:** her recipes are mainly Turkish, some English and French; she shares them with friends in those languages
- **Priority:** Must
- **Acceptance Criteria:**
  1. Given the UI switched to Turkish, then the labels for Recipes/Add/Search read "Tarifler"/"Ekle"/"Ara" (French: "Recettes"/"Ajouter"/"Rechercher").
  2. Given a French recipe, when the UI is Turkish, then the recipe text stays French.
  3. Given an unknown language code, then the app answers 404.
- **Traces:** derives_from (docs/project.md § Requirements) | tested_by (TST-013, TST-014, TST-015, TST-016) | supersedes (—) | superseded_by (—)

### REQ-005 — The course instance opens with sample recipes
- **Feature:** demo-data
- **Status:** approved
- **Since:** sprint 2
- **Changed:** —
- **Type:** functional
- **Actor:** the visitor of the public demo (and the presenter at 0:00)
- **Capability:** the course deployment starts with three sample recipes; running the seed again adds nothing twice
- **Rationale:** the demo opens on an empty list otherwise, and the public instance is writable — an emptied demo must be restorable without hand-typing recipes
- **Priority:** Must
- **Acceptance Criteria:**
  1. Given an empty course database, when the seed runs, then "Pancakes" (en), "Soupe à l'oignon" (fr) and "Mercimek çorbası" (tr) are listed.
  2. Given the seed has already run, when it runs again, then the recipe count is unchanged (idempotent).
  3. Given the course instance and the home instance, then they read different database files (`/data/recipebox.db` on the course server, `./data/app.db` at home), so a visitor on the course URL cannot reach a home recipe.
- **Traces:** derives_from (docs/project.md § Demo) | tested_by (TST-017, TST-018, TST-019, TST-021, TST-022) | supersedes (—) | superseded_by (—)
- **Note:** c3 is TST-021 (path resolution from `DATA_DIR`/`DB_FILE`); TST-019 covers DEC-004 only.

## Non-Functional Requirements

### REQ-101 — The course deployment fits its container
- **Feature:** deployment-limits
- **Status:** approved
- **Since:** sprint 2
- **Changed:** —
- **Type:** non-functional
- **Category:** performance / portability
- **Metric:** resident memory of the running container; the image's build target
- **Target:** RSS ≤ 512 MB while serving; the image builds for `linux/arm64`
- **Measurement:** `docker stats --no-stream` against the running image (`tests/e2e/container_check.sh`);
  baseline recorded in TCP-001 at 38.39 MiB (x86_64); the ARM64 build is verified by the first course deploy
- **Priority:** Must
- **Traces:** derives_from (docs/project.md § Technology) | tested_by (TST-020) | supersedes (—) | superseded_by (—)
- **Note:** measurement is on an idle page; load behaviour is unmeasured. The ARM64 build is the one part
  that cannot be proven locally (x86_64 host) — it is verified by the first deployment.

## Traceability Matrix

| REQ | Feature | Since | Tests | Sprint-2 work |
|---|---|---|---|---|
| REQ-001 | recipe-crud | 1 | TST-001…006 | — |
| REQ-002 | find-and-read | 1 | TST-007…010, TST-023, TST-024 | — |
| REQ-003 | shared-store | 1 | TST-011, TST-012, TST-020 | TASK-003 ✅ (TCP-001) |
| REQ-004 | ui-languages | 1 | TST-013…016 | — |
| REQ-005 | demo-data | 2 | TST-017…019, TST-021, TST-022 | TASK-002 ✅ |
| REQ-101 | deployment-limits | 2 | TST-020 | TASK-003 ✅ (TCP-001) |

## Retired Requirements

None.

## Out of scope (unchanged)

Accounts and login, native apps, offline/PWA, photos, import (URL/Instagram/OCR/PDF), shopping list,
meal planner, categories and tags, linked translations, export/sharing, cook mode, analytics. All of it
is backlog; none of it is needed for the demo. Source: `docs/project.md` § Out of scope.
