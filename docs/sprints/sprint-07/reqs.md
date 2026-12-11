---
gse:
  type: requirement
  sprint: 7
  branch: gse/sprint-07/integration
  status: approved
  carried_from: 6
  elicitation_summary: >
    Carried from sprint 6, which is where it was elicited: the end-user listed four requests verbatim in
    INT-002 ("search by ingredient", "search similar recipes including other languages", "app proposes
    recipe for selected ingredients", "cost calculation"). Two scope questions were resolved at sprint 6's
    REQS entry (OQ-002 -> normalised ingredient matching, DEC-021; OQ-003 -> same-language similarity first,
    DEC-022). Sprint 6 implemented request 3 only; requests 1, 2 and 4 stay in the pool with their sizes.
    Nothing was re-elicited for sprint 7.
  created: "2026-12-11"
  updated: "2026-12-11"
  traces:
    derives_from: [PLN-006]
    decided_by: [DEC-010, DEC-015, DEC-018, DEC-019, DEC-020, DEC-021, DEC-022, DEC-023, DEC-024, DEC-025]
---

# Requirements — Sprint 7 (seeded from sprint 6)

The complete current state of the project's requirements, carried over by `/gse:compound` Step 4.5 —
Sprint Consolidation, after sprint 6 was delivered as `v0.1.4`. Nothing here was re-elicited: every REQ entry
is sprint 6's, byte for byte. **All 11 active ids are present** (REQ-001…007, REQ-101…104); none has ever been
retired and no id has been reused. The first activity that edits this file sets `status: draft`.

**Carry-over facts, stated rather than silent** (none of them changes a requirement; the first two are
contradictions this file has to carry because they were written at sprint 6's close):

1. **`REQ-104`'s evidence is recorded twice, and the two records disagree.** Its `**Traces:**` bullet and its row
   in the Traceability Matrix say **c1–c3 unverified / unmeasured** at the cap; the Quality Coverage table's
   Performance row and the paragraph below it say **c1–c2 ✅** on `TST-044c`. The test asserts `worst < 2.0` s on
   the test client (`tests/test_propose.py:203`) — not the **500 ms on the course container** that c1 claims —
   and no test campaign records a `TST-044c` run, which c2 requires. **The ✅ is not reproduced evidence.** It is
   carried as written, with this note, rather than deleted: the claim was made, and deleting it quietly would
   hide both the claim and the fact that its fix produced it.
2. **`REQ-007` c3 says partial matches are "always counted"; the implementation stops counting above 2 000
   matching rows.** `READ_LIMIT = 2000` (`app/propose.py:28`) is the read budget against `MAX_RECIPES = 5000`,
   and the page's "and N more" is computed from the rows read. Not observable at today's data volume (tens of
   rows); wrong at the designed cap. Recorded in `compound.md` (Axe 1, *Technical Debt*); no requirement text
   was edited to match the code.
3. **`REQ-006` is still 0 of 3 and `REQ-101` c2b is still unverified.** `DEC-020` records the third deferral and
   binds **sprint 7**: deliver `TASK-004` or retire `REQ-006` with a DEC — no fourth deferral. The traceability
   check reports it (`AUD-001`, `alignment.md`) for the third sprint.
4. **`REQ-103`'s PASS expires with the course host** (RVW-095). Re-verify or retire at course end.
5. **The preview of sprint 6 stated the ranking rule backwards** (`preview.md:123-124`, "the shorter ingredient
   list wins" against c3's descending order). The requirement is right and the code follows it; the approved
   preview's sentence is a defect in that file, not here — recorded in `compound.md` Axe 1.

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
- **Note:** open defect in the folding rule, tracked as TASK-012 (advisor #3): a recipe stored with a capital `I` is unfindable by a query typed with dotless `ı`. It does not change this requirement's wording; it is a defect against criterion 2.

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
- **Note:** criterion 3 is TST-012 (app restart). Criteria 4 and 5 were verified on 2026-12-10 by TST-020 (`tests/e2e/container_check.sh`) — see evidence TCP-001. Criteria 4–5 were also re-observed on the real host by TST-033 (TCP-013), by different means.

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
- **Note:** c3 is TST-021 (path resolution from `DATA_DIR`/`DB_FILE`); TST-019 covers DEC-004 only. Since DEC-012 the course deployment seeds as a post-deployment step (DEC-004 amendment, RVW-092), so c1–c2 hold on every deploy of the course instance; home never seeds implicitly.

### REQ-006 — Run at home, on the LAN, without Docker
- **Feature:** home-instance
- **Status:** approved
- **Since:** sprint 4
- **Changed:** sprint 7 — criteria made observable from outside the machine (what "runs at home" means in checks); delivery scheduled as TASK-004 under DEC-020's deadline
- **Type:** functional
- **Actor:** the cook at home
- **Capability:** open one URL from a phone or tablet on the home network and read her own recipes
- **Rationale:** the card's whole purpose; today the app has only ever run on the course server or a laptop
- **Priority:** Must — restored at carry-over (see the header note); the card's purpose, per DEC-010
- **Delivery:** **scheduled for sprint 7 as TASK-004** (2 of 3 points). `DEC-020`'s deadline is this sprint: the criteria are **observed on the machine** or the requirement is retired with a DEC — no fourth deferral.
- **Scope note:** this is the **product**. Docker is not part of it: the home instance is `uv sync` + uvicorn on the old x86_64 machine, and the container exists only for the course deployment and for testing the deployment mechanics.
- **Acceptance Criteria:**
  1. **Reachable from the LAN, not from the machine itself.** Given the app running on the old machine, when **another device on the same network** (her phone or a laptop) opens `http://<machine>:8000/`, then it answers 200 and lists her recipes. A check run on the machine against `127.0.0.1` does not satisfy this criterion.
  2. **No Docker in the running path.** Given the machine, then the serving process is `uvicorn` started by `uv run`, no RecipeBox container exists (`docker ps` shows none), and the app answers with `docker` stopped.
  3. **Survives a reboot unattended.** Given the service installed as a `systemd` unit, when the machine reboots, then `systemctl is-enabled recipebox` is `enabled` and the URL answers 200 within 60 seconds **without anyone logging in**.
  4. **Holds her recipes, never the samples.** Given the instance, then the database is at `$DATA_DIR/$DB_FILE` (`./data/app.db` by default) and contains her recipes; the three demo titles are **absent**.
  5. **Fits the machine.** Given a 1 GB machine, then the resident memory of the serving process stays under **512 MB**, measured **on that machine** — the figure that matters for `REQ-101` c1 is this one, not the course host's.
- **Traces:** derives_from (docs/project.md § Technology, DEC-005) | tested_by (—) | supersedes (—) | superseded_by (—)

### REQ-007 — Propose a recipe from the ingredients she has
- **Feature:** propose-recipes
- **Status:** reviewed
- **Since:** sprint 6
- **Changed:** —
- **Type:** functional
- **Actor:** the cook at home
- **Capability:** name the ingredients on hand and see which of her own recipes she can cook now, best match first
- **Rationale:** decide what to cook from what is in the cupboard instead of scrolling every recipe
- **Priority:** Must
- **Acceptance Criteria:**
  1. Given Pancakes (flour, milk, eggs) and Soup (onions, butter, bouillon), when she selects flour, milk and eggs, then Pancakes is listed as a complete match and Soup is not listed at all.
  2. **Complete** vs **partial** is defined, not implied: a recipe is a *complete match* when every ingredient it lists is in her selection; otherwise it is a *partial match*, listed with the **original** lines of the ingredients she did not select.
  3. Ranking is one total order and has no exceptions: complete matches first, ordered by ingredient count descending then title; partial matches after them, ordered by selected ingredients used descending, then missing ingredients ascending, then title. Partial matches are **always counted**; at most 25 are rendered with the remainder stated — that is `REQ-104` c5's bound, not an exception to this criterion.
  4. Given a selection that matches nothing, then the page says so and proposes no recipe.
  5. An ingredient matches a selection when the two **normalised** strings contain one another on word boundaries — symmetric, so her typed "2 eggs" also matches a stored "eggs". The page displays the original line, never the normalised one.
  6. The normalisation is a **closed rule set**, applied to both sides, and the list below is the whole of it:
     case-fold and strip accents; strip a leading quantity; strip a leading unit from exactly
     `g kg mg ml cl dl l tbsp tsp cup cups pinch pinches slice slices clove cloves can cans` (each is a unit
     these recipes actually use, or a metric prefix of one); strip a leading article or quantifier from exactly
     `a an the of some any one`; singularise **every** token, including `-oes → -o` (`tomatoes → tomato`) and
     `-ies → -y`, dropping trailing punctuation. With that rule set: `1 pinch of salt` matches "salt",
     `2 slices of bread` matches "bread", `some salt` matches "salt", `200 g red lentils` matches "lentils",
     `2 tomatoes, chopped` matches "tomato", and `1 tablespoon of honey` does **not** match "honey" —
     `tablespoon` is deliberately absent: a rule that guesses is worse than one that misses (RVW-107/117).
- **Out of scope for this requirement:** cross-language matching (`TASK-019`) and quantities/prices (`TASK-016`).
- **Traces:** derives_from (TASK-015, INT-002, DEC-021) | tested_by (TST-041, TST-041b, TST-042, TST-042b, TST-044 — TCP-015) | supersedes (—) | superseded_by (—)

## Non-Functional Requirements

### REQ-101 — The deployments fit their environments
- **Feature:** deployment-limits
- **Status:** approved
- **Since:** sprint 2
- **Changed:** sprint 5 — criterion 2 split into c2a (verified by TCP-012) and c2b (REQ-006 c1, unverified); the compound wording let a PASS on one clause stand for both (RVW-076)
- **Type:** non-functional
- **Category:** portability / performance
- **Metric:** resident memory while serving; the environment each instance is built for
- **Target:**
  1. RSS ≤ 512 MB while serving, asserted by the container check (`TST-020`, TCP-008). The deploy records a
     corroborating **startup** sample — one `VmRSS` read after the seed, not a measurement under load (RVW-082).
  2. **Two independent clauses, both required (RVW-076):**
     - **c2a — course instance:** the course container is **built on the ARM64 course server** (no cross-build, no multi-arch manifest) and runs there. Observed by the deployment itself: the build happens on that host and the container reports its architecture.
     - **c2b — home product:** runs **natively on x86_64** Linux with no Docker; the container is a course/test vehicle, never a runtime dependency of the delivered app. This is `REQ-006` criterion 1 and is **not verified** (0/3, accepted by DEC-010).
  3. **Runtime** dependencies are pure Python (no compiled extension). Build and test groups may ship compiled wheels — `coverage`, `greenlet` and `playwright` do — provided each publishes an aarch64 wheel.
- **Measurement:** criterion 1 is measured **on the home machine** during `TASK-004` (sprint 7: RSS of the serving process) — its previous verifier, `TST-020`/`tests/e2e/container_check.sh`, belonged to the `e2e container` level **retired by DEC-027**, so the old trace is no longer a live verifier. `TCP-008` remains the historical observation on x86_64. **c2a** observed in the deployment log (`GSE-ARCH aarch64 Linux`, emitted inside the container) — note that this proves *running* on ARM64, and the build is evidenced by the same deployment's build log, not by the container's architecture. **c2b** needs the home install (TASK-004) — a container URL cannot evidence it. Criterion 3 by inspecting `uv.lock` per group.
- **Priority:** Must
- **Traces:** derives_from (docs/project.md § Technology, DEC-005) | tested_by (TASK-004 home measurement — criterion 1; TST-020 retired, DEC-027) | c2a: TCP-012 (TASK-010) | c2b: TASK-004 / REQ-006 c1 | supersedes (—) | superseded_by (—)
- **Delivery:** criteria 1 and 3 delivered. **c2 is not met:** c2a verified 2026-12-10 (TCP-012); **c2b unverified** — it is REQ-006 criterion 1, 0 of 3, accepted by DEC-010. Recording "c2 delivered" was the defect RVW-076 named.
- **Note:** clients — an iPhone or a tablet — are outside this requirement: they receive rendered HTML over HTTP and run none of this code.

### REQ-102 — The test suite reports its coverage
- **Feature:** test-evidence
- **Status:** approved
- **Since:** sprint 3
- **Changed:** sprint 4 — criterion 1 added (RVW-019) and reworked in RVW-055
- **Type:** non-functional
- **Category:** maintainability
- **Metric:** line coverage of `app/` and `seed.py`, measured by `pytest-cov`; and the share of declared TSTs the test tree names literally
- **Target:** ≥ **87 %** (`pyproject.toml → [tool.gse] coverage_floor`), and the figure is recorded in the sprint's test evidence
- **Acceptance Criteria:**
  1. Every declared TST id is backed by a **test definition** in `tests/` (a `def test_TST_NNN_…` name, a comment immediately above a `def test_…`, or a `.sh` suite header) — a mention in a comment alone does not count (RVW-055). The declared set is the shipped manifest `pyproject.toml → [tool.gse] declared_tsts`.
  2. The coverage floor and its enforcement point agree, and the floor is not in the global `addopts`.
- **Measurement:** the floor is enforced by `Dockerfile ARG TEST_CMD` (`--cov-fail-under=87`) — the deployment runs it; `TST-027` asserts the two agree and that the floor is **not** in the global `addopts`, so a single-file run fails on its tests, not on coverage. Measured 90.39 % in TCP-007; the tree measured **90.12 %** at `73aba33` (31 selected, 68 deselected) — see the sprint-5 test strategy's CI note and RVW-099.
- **Priority:** Must
- **Traces:** derives_from (PLN-002, GAP-06) | tested_by (TST-027 — criterion 2; TST-034 — criterion 1 (written, sprint 4)) | supersedes (—) | superseded_by (—)
- **Note:** a percentage alone can flatter — the evidence names what is *not* covered beside the number (the container path, `app/__main__.py`). The visual claims were covered from TCP-005 onward.

### REQ-103 — The public instance is reachable and keeps its data
- **Feature:** public-instance
- **Status:** approved
- **Since:** sprint 4
- **Changed:** sprint 6 — **redeploy scheduled** (TASK-018): the running instance is behind v0.1.3 (advisor #5), so the evidence below describes a build the public URL no longer serves
- **Type:** non-functional
- **Category:** reliability / deployability
- **Metric:** reachability and data survival of the course deployment
- **Target:** the course URL answers 200 over HTTPS; the three sample recipes are listed; a recipe added through the browser is still there after a redeploy; and a write carrying a foreign `Origin` is refused.
- **Acceptance Criteria:**
  1. Given the course URL, when it is requested over HTTPS, then it answers 200 and lists the three sample titles.
  2. Given a recipe created through the app's create form, when the instance is redeployed (new container, same volume), then that recipe is still there.
  3. Given a `POST` to the public URL carrying `Origin: https://evil.example`, then it is refused with 403 and stores nothing.
  4. Given the deployment record for the running instance, then it satisfies the ordering invariant enforced by TST-038.
- **Measurement:** **TST-033** — `PUBLIC_URL=https://… EXPECTED_HOST=… tests/e2e/deploy_check.sh add`, then `… MARKER_ID=<id> MARKER="<title>" … verify` between and after the redeploy: asserts 200 over HTTPS, the three sample titles, then that **that** marker is still there. The DELIVER TCP **must record the redeploy** (image digest or build id before and after): without it, a phase-2 PASS is not attributable to survival. Since DEC-016 the script requires `EXPECTED_HOST`, writes a nonce into the marker title, and `verify` does not delete the evidence (`clean` does). `tests/e2e/container_check.sh` (TST-020) is **not** evidence for this requirement: it speaks plain HTTP to `127.0.0.1`. Since RVW-075, **TST-038** parses every live deploy record and rejects one that does not satisfy the ordering invariant. Criterion 3 is verified in-process by **TST-040** and, from sprint 6 (TASK-018), by a live foreign-`Origin` probe added to `deploy_check.sh` — the advisor found precisely this behaviour on the deployed build (issue #5).
- **Priority:** Must
- **Delivery:** **verified 2026-12-11 against `bb9e117`** — TCP-016: phases 1–2 passed, the marker survived a container replacement, and `TST-045` observed the foreign-Origin write **refused with 403** on the host (it answered 404 on the earlier `7ddc3cd` build, which carried no TCP). The deployed build is **15 commits past `v0.1.3` and was unreviewed when deployed** (RVW-116). **Valid until the course instance is reaped** (RVW-095). Phases 1–2 passed against `https://miniproject-v01.gse.streamtex.org`; the marker survived a container replacement (`…T151758` → `…T151850`). **Valid until the course instance is reaped**: the host and token are course-scoped, so this PASS expires with them — re-verify or retire at course end (RVW-095).
- **Traces:** derives_from (docs/project.md § Demo, advisor ticket #1) | tested_by (TST-033 — TCP-013; c3 = TST-040 now, live probe in TASK-018) | implements TASK-010, TASK-018 | supersedes (—) | superseded_by (—)
- **Note:** the public demo stays writable and unauthenticated with sample data only — the card accepts that, and rewriting it is out of scope. "Through the browser" is exercised as an HTTP POST against the form's route, never through a real browser (RVW-100, open, LOW).

### REQ-104 — A proposal answers quickly on the course container
- **Feature:** propose-recipes
- **Status:** reviewed
- **Since:** sprint 6
- **Changed:** —
- **Type:** non-functional
- **Category:** performance
- **Metric:** time from submitting a selection to the proposal page being rendered
- **Target:** < 500 ms **at the store's designed cap**, `MAX_RECIPES` (5000) recipes with the worst-case ingredient count, measured server-side (handler duration, excluding the test client) on the course container
- **Measurement:** a test that fills the store to `MAX_RECIPES` (read from `app.settings`, never hard-coded), requests a three-ingredient proposal, and asserts the **max of 5 runs** stays under the bound; run where the app actually serves (the image build on the course host or the running container), recorded in the sprint's test evidence with its environment and population. 500 recipes is kept only as a cheap secondary gate — it cannot falsify the target on its own, because a linear scan over 500 lines is milliseconds.
- **Acceptance Criteria:**
  1. At `MAX_RECIPES` and the worst-case ingredient count, a three-ingredient proposal answers in < 500 ms (max of 5 runs) on the course container.
  2. The bound is measured server-side, and the measurement records its population and environment in the test evidence.
  3. An implementation whose cost grows with recipes × ingredient lines is rejected: the same proposal at 5000 recipes must not exceed 10× its time at 500 (the ratio gate, which is what catches O(n·m)).
  4. Given a request at the shape the page can produce — at most 20 selections, each ≤ `MAX_FIELD`, and at most `MAX_FIELD` characters in total after splitting — then the route answers `200` or refuses `400`, and the process stays under its memory ceiling. Larger requests never reach the application: the server's request-line limit rejects them before routing (`TCP-015` records this).
  5. Given a full store at `MAX_RECIPES`, then a proposal response lists at most 25 partial matches and states how many were omitted, so the response size is bounded independently of the store.
- **Priority:** should
- **Traces:** derives_from (TASK-015) | tested_by (TST-044, TST-044b — **c1–c3 unverified at the cap**, RVW-113) | supersedes (—) | superseded_by (—)

## Retired Requirements

None. No REQ has ever been retired; no id has been reused.

## Traceability Matrix

| REQ | Feature | Since | Tests | Latest work — evidence |
|---|---|---|---|---|
| REQ-001 | recipe-crud | 1 | TST-001…006 | — |
| REQ-002 | find-and-read | 1 | TST-007…010, TST-023, TST-024, TST-028…030 | TASK-007 ✅ (TCP-005); TASK-012 open (folding) |
| REQ-003 | shared-store | 1 | TST-011, TST-012, TST-020 | TASK-003 ✅ (TCP-001) |
| REQ-004 | ui-languages | 1 | TST-013…016 | — |
| REQ-005 | demo-data | 2 | TST-017…019, TST-021, TST-022 | TASK-002 ✅ |
| REQ-101 | deployment-limits | 2 | TST-020 (c1); c2a = TCP-012; **c2b = REQ-006 (0/3)** | TASK-010 ✅ (TCP-013) |
| REQ-006 | home-instance | 4 | **none yet — TSTs written at TESTS**; every criterion observed on the machine | **TASK-004 (sprint 7)** |
| REQ-103 | public-instance | 4 | TST-033 ✅ + TST-045 ✅ (TCP-016); TST-038 enforces the record | TASK-010 ✅; TASK-018 ✅ (TCP-016) |
| REQ-007 | propose-recipes | 6 | TST-041, 041b, 042, 042b, 044 ✅ (TCP-015) | TASK-015 ✅ (TCP-015) |
| REQ-104 | propose-recipes | 6 | TST-044 (c4–c5) ✅; **c1–c3 unmeasured** | TASK-015 ✅ (TCP-015) |
| REQ-102 | test-evidence | 3 | TST-027 (c2); TST-034 (c1 ✅, TCP-010) — **TST-032 is not evidence for this REQ** | TASK-006 (sprint 4) |

## Quality Coverage

_Carried from sprint 6, which carried it from sprint 5 (run for sprint 4, Full mode; the Lightweight skips of sprints 2–3 are superseded by DEC-006). **It has not been re-run since sprint 4** — `RVW-113`'s first remedy clause ("re-run the matrix for sprint 6") was not applied: this note is the evidence, and two rows were edited instead._

| Dimension | Covered by | Gap / action |
|---|---|---|
| Performance | **REQ-104 c1–c2 ✅** (TST-044c: 5000 recipes, max of 5 runs, under 0.5 s) *(as written at sprint 6's close — see carry-over fact 1: no campaign records that run, and the test asserts 2 s, not 0.5 s)*; REQ-101 c1 | — |
| Reliability | **REQ-103** ✅ (reachable, survives redeploy — TCP-016) | REQ-006 c1–c3 still unverified (TASK-004, pool; **DEC-020**) |
| Security | **REQ-103 c3** (foreign-`Origin` writes refused: TST-040 in-process, live probe in TASK-018); write path bounded (DEC-014); no auth, sample data only | authentication is out of scope by the card; **cross-site writes are not** — found as RVW-087 and again as advisor #5 |
| Maintainability | REQ-102 c1–c2 (coverage floor, machine-referencable TSTs) | c1 true on disk; TST-034 asserts it (fixed in RVW-055) |
| Usability | REQ-002 c4 (44 px, no horizontal scroll, measured in a browser), REQ-004 (three languages) | — |
| Accessibility | REQ-002 c4 (target size), WCAG 3.1.2 (`lang` on foreign text, sprint 2) | no keyboard/screen-reader audit — accepted for scope |
| Compatibility | REQ-101 (ARM64 course / x86_64 home), REQ-002 (360×640, 768×1024, 1280×800) | iOS WebKit untested (Chromium only) |
| Deployment & operations | REQ-003 c4–c5, **REQ-101 c2a, REQ-103** — all verified by TCP-016; deployment configuration versioned (`deploy/`, DEC-017) | **REQ-101 c2b** (home product native x86_64) is not — it is REQ-006 c1, 0/3 under DEC-010 |

**One gap remains, and it is the same gap for the third sprint:** REQ-006 — including REQ-101 c2b, which is the
same claim — has **no verifier and 0 of 3 criteria met**. `DEC-020` records the third deferral and binds sprint 7:
deliver `TASK-004` or retire it. `REQ-104` c1–c2 are **claimed** measured at the cap (`TST-044c`); as carry-over
fact 1 records, no campaign supports that claim and the test's own assertion is a 2 s regression guard on the test
client. c4 was amended at sprint 6 to the request shape the page can actually produce, since a larger one never
reaches the application.

## Open Questions

_None pending. The three questions raised for requests 1, 2 and 4 were resolved at sprint 6's DESIGN and are not
carried (`OQ-004` → `DEC-023`, ingredients become structured rows; `OQ-005` → `DEC-024`, an editable price table in
euros with no stored totals; `OQ-006` → `DEC-025`, a canonical ingredient vocabulary with per-language aliases).
`OQ-advisor-2` was resolved earlier by `DEC-006`. Their resolutions are the DEC ids; the questions stay in
`docs/sprints/sprint-06/reqs.md` where they were raised._

## Out of scope (unchanged)

Accounts and login, native apps, offline/PWA, photos, import (URL/Instagram/OCR/PDF), shopping list,
meal planner, categories and tags, linked translations, export/sharing, cook mode, analytics. All of it
is backlog; none of it is needed for the demo. Source: `docs/project.md` § Out of scope.
