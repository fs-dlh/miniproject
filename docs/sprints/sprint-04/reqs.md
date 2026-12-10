---
gse:
  type: requirement
  sprint: 4
  branch: gse/sprint-04/integration
  status: approved
  carried_from: 3
  created: "2026-12-10"
  updated: "2026-12-10T14:50:00Z"
  elicitation_summary: "User clarification, sprint 4: Docker/Hetzner is the course and test vehicle; the final product runs natively with no container (recorded in docs/project.md, REQ-101 and DEC-005). No new feature was elicited. Sprint 4 puts the app where the demo runs, and that exposed three requirement defects: REQ-101's ARM64 criterion had been 'deferred' since sprint 2 and is now this sprint's deliverable; the home instance (the product's purpose) had no requirement at all, which is why traceability scored 5.8; and nothing said the public URL must be reachable and keep its data. REQ-102 gained one criterion after RVW-019: every declared TST must be findable in the test tree."
  traces:
    derives_from: [PLN-003]
    decided_by: [DEC-001, DEC-002, DEC-004, DEC-005, DEC-006]
---

# Requirements — Sprint 4

Carried from sprint 3 (9 active REQs, 7 carried unchanged). Three changes this sprint: **REQ-101**
criterion 2 undecided → this sprint's deliverable; **REQ-006** added (home instance) and **REQ-103** added
(public reachability); **REQ-102** gained one criterion.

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
- **Traces:** derives_from (docs/project.md § Requirements) | tested_by (TST-007, TST-008, TST-009, TST-010, TST-023, TST-024, TST-028, TST-029, TST-030) | supersedes (—) | superseded_by (—)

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
  3. Given the service restarts (either instance), then the remaining recipes are still there.
  4. *Course instance only:* given the container is stopped and started again on the same `/data`, then the recipes are still there.
  5. *Course instance only:* given the app is redeployed (new image, same `/data`), then the recipes are still there. Home persistence across a reboot belongs to REQ-006 c2.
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
- **Traces:** derives_from (docs/project.md § Requirements) | tested_by (TST-013, TST-014, TST-015, TST-016, TST-031) | supersedes (—) | superseded_by (—)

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
- **Traces:** derives_from (docs/project.md § Demo) | tested_by (TST-017, TST-018, TST-019, TST-021, TST-022, TST-035, TST-036) | supersedes (—) | superseded_by (—)
- **Note:** c3 is TST-021 (path resolution from `DATA_DIR`/`DB_FILE`); TST-019 covers DEC-004 only.

### REQ-006 — Run at home, on the LAN, without Docker
- **Feature:** home-instance
- **Status:** approved
- **Since:** sprint 4
- **Changed:** —
- **Type:** functional
- **Actor:** the cook at home
- **Capability:** open one URL from a phone or tablet on the home network and read her own recipes
- **Rationale:** the card's whole purpose; today the app has only ever run on the course server or a laptop
- **Delivery:** **0 of 3 criteria verified** — the verifier arrives with TASK-004 (pool). No test exercises a native install.
- **Priority:** Must — the card's purpose. Scheduled as TASK-004 (pool, `deferred_until: 2026-12-10T18:00`); until then DELIVER requires a verifier or an explicit acceptance DEC, which is the gate working rather than a reason to call the need smaller.
- **Scope note:** this is the **product**. Docker is not part of it: the home instance is `uv sync` + uvicorn on the old x86_64 machine, and the container exists only for the course deployment and for testing the deployment mechanics.
- **Acceptance Criteria:**
  1. Given the old 1 GB Linux machine with the app installed natively (`uv sync` + one uvicorn worker, no Docker), when a phone on the same LAN opens the URL, then it answers 200 and lists the recipes.
  2. Given the app running there, when the machine reboots, then the service comes back without a manual start (systemd unit enabled).
  3. Given the home instance, then its database is `./data/app.db` and it holds real recipes, never the sample set.
- **Traces:** derives_from (docs/project.md § Technology, DEC-005) | tested_by (—) | supersedes (—) | superseded_by (—)

## Non-Functional Requirements

### REQ-101 — The deployments fit their environments
- **Feature:** deployment-limits
- **Status:** approved
- **Since:** sprint 2
- **Changed:** sprint 4 — criterion 2 stayed deferred: the first deploy was postponed (TASK-010 → sprint 5)
- **Type:** non-functional
- **Category:** portability / performance
- **Metric:** resident memory while serving; the environment each instance is built for
- **Target:**
  1. RSS ≤ 512 MB while serving, asserted in the container check.
  2. The **course container** builds on the ARM64 course server (no cross-build, no multi-arch manifest). The home product runs natively on **x86_64** Linux with no Docker: the container is a course/test vehicle, never a runtime dependency of the delivered app.
  3. **Runtime** dependencies are pure Python (no compiled extension). Build and test groups may ship compiled wheels — `coverage`, `greenlet` and `playwright` do — provided each publishes an aarch64 wheel.
- **Measurement:** criterion 1 asserted by `tests/e2e/container_check.sh` (TCP-008); criterion 2 **not observable yet** — it needs the deploy that was postponed; criterion 3 by inspecting `uv.lock` per group.
- **Priority:** Must
- **Traces:** derives_from (docs/project.md § Technology, DEC-005) | tested_by (TST-020 — criterion 1 only) | criterion 2: **no verifier — deferred with TASK-010 (sprint 5)** | supersedes (—) | superseded_by (—)
- **Delivery:** criteria 1 and 3 delivered; **criterion 2 deferred 2026-12-10** (RVW-053)
- **Note:** clients — an iPhone or a tablet — are outside this requirement: they receive rendered HTML over HTTP and run none of this code.

### REQ-102 — The test suite reports its coverage
- **Feature:** test-evidence
- **Status:** approved
- **Since:** sprint 3
- **Changed:** —
- **Type:** non-functional
- **Category:** maintainability
- **Changed:** sprint 4 — criterion added: every declared TST is machine-referencable (RVW-019)
- **Metric:** line coverage of `app/` and `seed.py`, measured by `pytest-cov`; and the share of declared TSTs the test tree names literally
- **Target:** ≥ **87 %** (`pyproject.toml → [tool.gse] coverage_floor`), and the figure is recorded in the sprint's test evidence
- **Acceptance Criteria:**
  1. Every `.gse`-declared TST id appears as the literal string in the test tree, so `grep -r TST- tests/` finds each one.
  2. The coverage floor and its enforcement point agree, and the floor is not in the global `addopts`.
- **Measurement:** the floor is enforced by `Dockerfile ARG TEST_CMD` (`--cov-fail-under=87`) — the deployment runs it; `TST-027` asserts the two agree and that the floor is **not** in the global `addopts`, so a single-file run fails on its tests, not on coverage. Measured 90.39 % in TCP-007
- **Priority:** Must
- **Traces:** derives_from (PLN-002, GAP-06) | tested_by (TST-027 — criterion 2; TST-034 — criterion 1, to be written with TASK-006) | supersedes (—) | superseded_by (—)
- **Note:** a percentage alone can flatter — the evidence names what is *not* covered beside the number (the container path, `app/__main__.py`). The visual claims were covered from TCP-005 onward.

### REQ-103 — The public instance is reachable and keeps its data
- **Feature:** public-instance
- **Status:** approved
- **Since:** sprint 4
- **Changed:** —
- **Type:** non-functional
- **Category:** reliability / deployability
- **Metric:** reachability and data survival of the course deployment
- **Target:** the course URL answers 200 over HTTPS; the three sample recipes are listed; a recipe added through the browser is still there after a redeploy
- **Measurement:** **TST-033** — `PUBLIC_URL=https://… tests/e2e/deploy_check.sh add`, then `… MARKER_ID=<id> MARKER="<title>" … verify` between and after the redeploy: asserts 200 over HTTPS, the three sample titles, then that **that** marker is still there. `tests/e2e/container_check.sh` (TST-020) is **not** evidence for this requirement: it speaks plain HTTP to `127.0.0.1`.
- **Priority:** Must
- **Delivery:** **deferred 2026-12-10** — the user declined to provision a paid Hetzner instance this sprint. TST-033 exists and its guards are written; phases 1–2 await a deployed URL. Not delivered, not silently dropped (RVW-054).
- **Traces:** derives_from (docs/project.md § Demo, advisor ticket #1) | tested_by (TST-033 — to be written with TASK-010) | implements TASK-010 | supersedes (—) | superseded_by (—)
- **Note:** the public demo stays writable and unauthenticated with sample data only — the card accepts that, and rewriting it is out of scope.

## Traceability Matrix

| REQ | Feature | Since | Tests | Sprint-2 work |
|---|---|---|---|---|
| REQ-001 | recipe-crud | 1 | TST-001…006 | — |
| REQ-002 | find-and-read | 1 | TST-007…010, TST-023, TST-024, TST-028…030 | TASK-007 ✅ (TCP-005) |
| REQ-003 | shared-store | 1 | TST-011, TST-012, TST-020 | TASK-003 ✅ (TCP-001) |
| REQ-004 | ui-languages | 1 | TST-013…016 | — |
| REQ-005 | demo-data | 2 | TST-017…019, TST-021, TST-022 | TASK-002 ✅ |
| REQ-101 | deployment-limits | 2 | TST-020 (c1 only) | c2 **no verifier — deferred** (TASK-010 → sprint 5) |
| REQ-006 | home-instance | 4 | **0/3 — none** | TASK-004 (pool, deferred to 18:00) |
| REQ-103 | public-instance | 4 | TST-033 (written, **not run**) | **deferred** with TASK-010 → sprint 5 |
| REQ-102 | test-evidence | 3 | TST-027 (c2); TST-034 (c1, to be written) — **TST-032 is not evidence for this REQ** | TASK-006 (sprint 4) |

## Quality Coverage

Run for sprint 4 (Full mode; the Lightweight skips of sprints 2–3 are superseded by DEC-006).

| Dimension | Covered by | Gap / action |
|---|---|---|
| Performance | REQ-101 c1 (RSS ≤ 512 MB, asserted) | no latency target — accepted: one user, LAN |
| Reliability | — | **REQ-103 deferred**, REQ-006 c1–c3 unverified (TASK-004, pool) |
| Security | accepted risk, recorded in sprint-2 design § Security Notes: no auth, public demo holds sample data only | not an NFR because the card scopes it out |
| Maintainability | REQ-102 c1–c2 (coverage floor, machine-referencable TSTs) | c1 true on disk; TST-034 asserts it (fixed in RVW-055) |
| Usability | REQ-002 c4 (44 px, no horizontal scroll, measured in a browser), REQ-004 (three languages) | — |
| Accessibility | REQ-002 c4 (target size), WCAG 3.1.2 (`lang` on foreign text, sprint 2) | no keyboard/screen-reader audit — accepted for scope |
| Compatibility | REQ-101 (ARM64 course / x86_64 home), REQ-002 (360×640, 768×1024, 1280×800) | iOS WebKit untested (Chromium only) |
| Deployment & operations | REQ-003 c4–c5 | **REQ-101 c2 and REQ-103 are both deferred** — they share the postponed deploy |

**Two gaps this matrix surfaces, both untested:** availability of the home box (REQ-006 c2) and
reachability of the public URL (REQ-103). Both are stated and neither has a verifier yet — that is the
honest state, recorded rather than waived.

## Retired Requirements

None.

## Out of scope (unchanged)

Accounts and login, native apps, offline/PWA, photos, import (URL/Instagram/OCR/PDF), shopping list,
meal planner, categories and tags, linked translations, export/sharing, cook mode, analytics. All of it
is backlog; none of it is needed for the demo. Source: `docs/project.md` § Out of scope.
