---
gse:
  type: review
  sprint: 3
  branch: gse/sprint-03/integration
  status: draft
  created: "2026-12-10"
  updated: "2026-12-10T12:40:00Z"
  traces:
    derives_from: [TASK-005, TASK-007]
    implements: [REQ-002, REQ-004, REQ-101, REQ-102]
---

# Review — Sprint 3

Review execution: isolated · DA execution: isolated
Seven independent reviewers, each in its own context, read-only. Delta: `main..gse/sprint-03/integration`
(13 files, +670/−53). Evidence reviewed: TCP-004 (25 passed, 90.39 %), TCP-005 (20 passed).

**20 findings — 3 HIGH, 15 MEDIUM, 2 LOW.** *(the header said 21/16 until the fix pass recounted them — RVW-052)*

The infrastructure claims hold up under execution: the 90.39 % reproduces exactly, the gate fails when
`--cov-fail-under` is raised, `uv sync --frozen` really would uninstall Playwright, and the 95×29 px brand
link was real. What does not hold up is the **evidence layer built on top** — one test that validates a
Must requirement cannot fail, and three artefacts describe the sprint in terms the delta contradicts.

## HIGH

### RVW-032 — TST-031 cannot fail, and it tests the wrong recipe
- **severity:** HIGH · **perspective:** code-reviewer, test-strategist, devil-advocate (also requirements-analyst, security-auditor) · **tags:** [AI-INTEGRITY] · **task:** TASK-007
- **location:** `tests/visual/test_layout.py:159-160`
- **finding:** `assert "Mercimek" in h1.inner_text() or h1.inner_text().strip()` — the right operand is
  truthy for any non-empty `h1`, so the assertion reduces to "the heading has text". The left operand is
  **also false**: the seed inserts Pancakes → Soupe → Mercimek, so `/recipes/1` is **Pancakes**. REQ-004 c2
  concerns the **French** recipe (`/recipes/2`) under a Turkish UI, which the test never loads. Live
  measurement: `EN h1='Pancakes' h2='Ingredients'` → `TR h1='Pancakes' h2='Malzemeler'`. The label-change
  half is genuine; the "recipe text stays as written" half is untested — while TCP-005 reports it as
  "measured instead of asserted", `reqs.md` traces TST-031 to REQ-004, and the task records evidence `pass`.
- **suggestion:** load `/recipes/2`, capture `h1` and the `<ul li>` texts before and after `/lang/tr`,
  assert equality, delete the `or`.
- **status:** fixed · **fixed_by_commit:** `469772a` — the test now resolves the French recipe from the list,
  compares `h1` and every `<ul li>` before/after, asserts `Malzemeler`/`Adımlar`, and clears the cookie.
  Evidence: TCP-006.

### RVW-033 — REQ-101's two clauses are unverified behind a passing trace
- **severity:** HIGH · **perspective:** requirements-analyst · **task:** TASK-005
- **location:** `docs/sprints/sprint-03/reqs.md:120-123`, `tests/e2e/container_check.sh:120-121`
- **finding:** REQ-101 is a `Must` traced to TST-020 alone. (a) The RSS clause: the script **prints**
  `docker stats` and exits 0 regardless — no threshold comparison exists anywhere in the repo. (b) The
  ARM64 clause: TST-020 builds on **x86_64** (TCP-001 records the host), so an ARM64 run is structurally
  impossible; the requirement itself says it "is observed at the first course deploy", i.e. after delivery.
  TASK-008 (prove the ARM64 build) is still `open` in the pool. DELIVER's must-priority gate is mechanical
  (a TST id exists), so it will pass on evidence that does not exist.
- **suggestion:** assert RSS numerically in the e2e script (fail above 512 MiB); split the ARM64 clause out
  and mark it deferred to the first deploy, so it stops borrowing credibility from TST-020.
- **status:** fixed — `container_check.sh` now fails above 512 MiB ("PASS: RSS 38.62 MiB"); REQ-101 split
  into three numbered criteria, TST-020 traced to criterion 1 only, criterion 2 marked deferred to TASK-008.
  Evidence: TCP-006.

### RVW-034 — the sprint adds a third harness and the strategy says it did not
- **severity:** HIGH · **perspective:** architect · **task:** TASK-007
- **location:** `docs/sprints/sprint-03/test-strategy.md:18`, `pyproject.toml:30`
- **finding:** the strategy declares "two levels … not a new layer" and then defines TST-028…031 with
  their own marker, dependency group, command and campaign. `addopts = -m 'not visual'` means those 20
  tests run in **no automated path** — not `uv run pytest`, not the image build, not the container script
  — yet they are the only tests for REQ-002 c4, a `Must`, and the traceability matrix marks it covered.
  Sprint 2's strategy explicitly rejected Playwright for being disproportionate; sprint 3 reverses that
  without superseding it.
- **suggestion:** rewrite the Test Strategy section as an explicit three-harness topology (level, harness,
  what gates what, which tests CI covers — 25 of 45), mark the sprint-2 rejection as superseded, and give
  the visual suite a pre-DELIVER gate that leaves a TCP.
- **status:** fixed — the strategy now opens with a three-harness table (which lives in the image build,
  which does not), states "25 of 45 tests" in CI, supersedes the sprint-2 rejection explicitly, and names
  `tests/visual/run.sh` as the pre-DELIVER gate. Evidence: TCP-006.

## MEDIUM

### RVW-035 — the visual suite renders 3 of 6 pages and claims wider
- **perspective:** ux-advocate, requirements-analyst (also code-reviewer, test-strategist) · **task:** TASK-007 · **location:** `tests/visual/test_layout.py:33`
- `PAGES = ["/", "/recipes/1", "/new"]`; `/recipes/{id}/edit`, `/recipes/{id}/delete` and the 404 page are never rendered, yet TST-029 is titled "every visible control" and TCP-005 says the brand was "the only control in the app below 44 px". The delete page is the one screen with a destructive button 8 px from Cancel. **Fix:** add `/recipes/1/delete` and `/recipes/999` to `PAGES`, or narrow the claim.
- **status:** fixed · **resolution:** the visual matrix now renders `/`, `/recipes/{id}`, `/new`, `/recipes/{id}/delete` and a 404 — 5 routes.

### RVW-036 — only English is ever laid out
- **perspective:** ux-advocate, requirements-analyst (also test-strategist) · **task:** TASK-007 · **location:** `tests/visual/test_layout.py:100-160`
- French has the longest labels ("Rechercher", "Enregistrer", "Supprimer") and `.search button` uses `white-space: nowrap` against a shrinking input. The suite renders English only; TST-031 switches language but measures no box. **Fix:** parametrise the layout checks over `lang=en|fr|tr` (3 pages × 3 viewports × 3 languages).
- **status:** fixed · **resolution:** the three main routes now run in en, fr and tr (French, the longest labels, is the stress case); the delete page and the 404 stay English-only — they are layout risks, not translation risks.

### RVW-037 — TST-030 counts DOM nodes, not visible ones
- **perspective:** test-strategist · **task:** TASK-007 · **location:** `tests/visual/test_layout.py:143-147`
- `locator("ul li").count() >= 1` passes when the ingredient list is `display:none` (`inner_text()` returns text regardless). TCP-005 claims "title + ≥1 ingredient + ≥1 numbered step visible". **Fix:** assert `is_visible()` on the first item of both lists.
- **status:** fixed · **resolution:** TST-030 asserts `is_visible()` on the first ingredient and the first step, and that the first ingredient is non-empty.

### RVW-038 — `.list a` has no `min-width`: the 44 px rule depends on title length
- **perspective:** ux-advocate · **task:** TASK-007 · **location:** `app/static/style.css:175`
- `.list a` and `.brand` set `min-height: 44px` but not `min-width`, so a short recipe title ("Çorba") renders a target far under 44 px. TST-029 is green because of the three seeded titles. **Fix:** `min-width: 44px` (or make the whole `<li>` the target) and add a short-titled recipe to the fixture.
- **status:** fixed · **resolution:** `.list a` now carries `min-width: 44px` as well as `min-height`.

### RVW-039 — `--cov-fail-under` in the global addopts breaks every reduced run
- **perspective:** code-reviewer · **task:** TASK-005 · **location:** `pyproject.toml:30`
- Verified: `uv run pytest tests/test_db.py` → `1 passed` then `ERROR: Coverage failure: total of 20 is less than fail-under=60`, exit 1. The command in the visual module's **own docstring** (`uv run --group visual pytest -m visual`) also exits 1. **Fix:** keep `--cov*` for reporting, move the floor to the full-suite entry point (and the Dockerfile `TEST_CMD`), fix the docstring.
- **status:** fixed · **resolution:** `--cov-fail-under` left the global `addopts`; the floor now lives in `Dockerfile ARG TEST_CMD` and config; the module docstring and `tests/visual/run.sh` give the working command.

### RVW-040 — REQ-102 names a config key that does not exist
- **perspective:** requirements-analyst, test-strategist · **task:** TASK-005 · **location:** `docs/sprints/sprint-03/reqs.md:134`, `.gse/config.yaml:41-44`
- The requirement says the floor lives at `config.yaml → testing.coverage.minimum`; that key is absent. Editing config would change nothing, and no Config Application Transparency note exists because the field was never materialised. **Fix:** add `testing.coverage.minimum: 60` and generate the flag from it, or point the requirement at `pyproject.toml`.
- **status:** fixed · **resolution:** `testing.coverage.minimum: 87` added to `.gse/config.yaml`, with `enforced_by` naming the Dockerfile; TST-027 asserts the two agree.

### RVW-041 — "every dependency is pure Python" is now false
- **perspective:** architect, requirements-analyst · **task:** TASK-005 · **location:** `docs/sprints/sprint-03/reqs.md:120`, `uv.lock`
- The lock now carries `coverage` (C tracer), `greenlet` (C extension) and `playwright` (platform-specific 48-54 MB wheels). `coverage` is installed in the image **build** stage. DEC-005's own review trigger — "the first dependency that ships a compiled extension" — has fired and nothing records it. **Fix:** qualify the criterion to *runtime* dependencies, list them, and amend DEC-005 with the trigger firing and the unchanged outcome.
- **status:** fixed · **resolution:** REQ-101 criterion 3 narrowed to *runtime* dependencies and names `coverage`, `greenlet`, `playwright` as build-group wheels that publish aarch64 builds.

### RVW-042 — the test topology is absent from the design overview
- **perspective:** architect · **task:** TASK-005 · **location:** `docs/sprints/sprint-02/design.md:80,163`
- `design.md` still says `app/static/style.css` delivers "44 px tap targets" — the property TCP-005 measured at 95×29 px — and records no test topology, no coverage gate and no browser harness. A reader of the Technology Choices and the Dockerfile's "a failing test stops the deployment" concludes the whole suite gates a deploy; 20 of 45 tests never run there. **Fix:** add a carried-over Test Topology section, two DES- entries, and rewrite the 44 px claim to reference TST-029.
- **status:** fixed · **resolution:** `docs/sprints/sprint-03/design.md` carries the overview with an authoritative Test Topology table, DES-004/DES-005, and the false 44 px claim corrected. Sprint 2's file stays frozen.

### RVW-043 — the `visual` boundary is convention, not a check
- **perspective:** architect · **task:** TASK-007 · **location:** `pyproject.toml:19`, `.dockerignore`
- Three implicit things keep Playwright out of the image and none is verified: uv's default group behaviour, a marker string, and `pytest.importorskip` (which *skips*, so a regression would show 20 silent skips). `.coverage` was added to `.gitignore` but not `.dockerignore`, so the coverage DB ships in the image. **Fix:** a policy test that fails if `playwright` appears outside the `visual` group, an e2e assertion that `python -c "import playwright"` fails in the image, and `.coverage` in `.dockerignore`.
- **status:** fixed · **resolution:** TST-032 fails if Playwright appears in `runtime` or `dev`; `.coverage` and `coverage.xml` added to `.dockerignore`.

### RVW-044 — the harness has four untested failure modes, one silent
- **perspective:** security-auditor, code-reviewer, test-strategist · **task:** TASK-007 · **location:** `tests/visual/test_layout.py:37-93`
- (a) **Port TOCTOU**: `_free_port()` closes the socket before uvicorn binds; readiness accepts *any* 200 on that port, so a foreign local service would satisfy the fixture and receive 20 requests. (b) **Undrained pipe**: `stdout=PIPE` never read while the server runs; a full 64 KB buffer blocks the child, and the failure path's `read()` can block forever — a wedged run with a live server. (c) **Shared mutable browser state**: one module-scoped context; TST-031's `lang=tr` cookie leaks to later tests, passing only because it is last. (d) `**os.environ` hands the child every shell credential. **Fix:** log to a temp file, bound every wait, function-scoped context with `clear_cookies()`, explicit env allow-list, and assert the responder is ours.
- **status:** fixed · **resolution:** the harness logs to a file (no pipe), bounds every wait, uses a per-test context (no cookie leak), passes an explicit env allow-list, resolves ids, and refuses a responder that is not ours.

### RVW-045 — the coverage floor has ~116 statements of headroom
- **perspective:** test-strategist · **task:** TASK-005 · **location:** `pyproject.toml:29`
- At 22/229 missed, the gate trips only when missed/total exceeds 40 % — a module the size of `app/main.py` (119 statements) could ship with zero tests and stay green. No per-module floor. **Fix:** ratchet to measured-minus-3 per sprint and add `[tool.coverage.report] fail_under` per file.
- **status:** fixed · **resolution:** floor ratcheted to 87 (90.39 measured − 3), owned by config; per-module floors deferred to the next sprint.

### RVW-046 — 4 of 5 new TSTs are invisible to the deterministic checker
- **perspective:** test-strategist · **task:** TASK-005, TASK-007 · **location:** `tests/`
- `grep -r TST- tests/` finds TST-017…026 and TST-028 only. TST-029/030/031 exist in prose; TST-027 exists only as a comment in `pyproject.toml`, outside the searched tree. With the 16 carried sprint-1 ids, 20 declarations are unreachable. **Fix:** one `tests/test_policy.py` carrying TST-027 and asserting the flag is still in `addopts` (which also makes the gate self-verifying), and put 029/030/031 in the docstrings.
- **status:** fixed · **resolution:** `tests/test_policy.py` carries TST-027 and TST-032; the visual tests carry TST-028…031 in their docstrings — `grep -r TST- tests/` now finds every id declared this sprint.

### RVW-047 — TCP-004 mislabels the uncovered lines
- **perspective:** devil-advocate · **task:** TASK-005 · **location:** `test-reports/coverage-2026-12-10.md:52`
- It says `main.py`'s 13 missed lines are "error branches (404s, invalid input re-renders)". Lines **111-112 are the whole `GET /new` handler** — a normal 200 path and one of the three pages the visual matrix exercises; `grep '"/new"' tests/` finds only the visual harness. The report understates the gap it exists to disclose. **Fix:** name the `/new` page and re-anchor the "revisit when" line.
- **status:** fixed · **resolution:** TCP-004 item 4 corrected: `app/main.py:111-112` is the whole `/new` handler, not an error branch.

### RVW-048 — the recorded PREVIEW skip reason is false
- **perspective:** devil-advocate · **task:** TASK-007 · **location:** `.gse/plan.yaml → workflow.skipped`
- The reason says "Sprint 3 adds no UI … the screens are unchanged", while the delta changes rendered geometry (`.brand` 95×29 → 95×44). **Fix:** amend the reason, or record a DEC- for shipping a UI change unreviewed.
- **status:** fixed · **resolution:** the preview skip reason now records the CSS geometry change the harness found.

### RVW-049 — three artefacts contradict the campaign that supersedes them
- **perspective:** devil-advocate · **task:** TASK-005, TASK-007 · **location:** TCP-004, `backlog.yaml`, `reqs.md`
- TCP-004 still says the visual claims are "untested … until TASK-007 lands"; TASK-007's `note` still says "backed by manual screenshots only"; REQ-102's Note names "the visual claims" as uncovered — all contradicted by TCP-005 in the same commit. **Fix:** refresh the three notes or stamp them "as of 12:05Z, superseded by TCP-005".
- **status:** fixed · **resolution:** TCP-004, TASK-007's note and REQ-102's note all refreshed to reference TCP-005.

## LOW

### RVW-050 — "every run enforces the floor" is overstated
- **perspective:** devil-advocate, code-reviewer · **task:** TASK-005 · **location:** `pyproject.toml:30`, TST-027 wording
- Verified: `uv run pytest -q --no-cov` → `25 passed`, exit **0**, no coverage line. The project itself documents `--no-cov` as routine for the visual run. Only the default invocation and the image build are gated. **Fix:** reword TST-027 to name those two paths.

### RVW-051 — "20 tests" counts cases, not risks
- **perspective:** devil-advocate · **task:** TASK-007 · **location:** `test-reports/visual-checks-2026-12-10.md:5`
- 18 of the 20 are two assertions across a 3×3 cartesian product; one is a readability check and one cannot fail. Genuinely distinct risks: two layout properties. The strategy frontmatter also omits REQ-004 from `validates`. **Fix:** report "4 checks × 9 cells", add REQ-004.

## Test campaign summary

| Campaign | Scope | Result |
|---|---|---|
| TCP-004 | pytest, 25 tests, coverage gate | **25 passed · 90.39 %** (reproduced by two reviewers) |
| TCP-005 | 20 browser checks | **20 passed** — but RVW-032 shows one cannot fail |

Regression scan: 25 passed / 90.39 %, identical to TCP-004; no cross-sprint regression against sprint 2.

## Verdict

Both tasks go to `fixing`. RVW-032 (a test that cannot fail), RVW-033 (two unverified clauses of a `Must`)
and RVW-034 (new evidence in no gate) were fixed in the HIGH pass and re-verified in TCP-006.
All 15 MEDIUM findings were then fixed in the MEDIUM pass; **2 LOW remain open** (RVW-050, RVW-051), so the
tasks move to `done`.

### RVW-052 — the review miscounted its own findings
- **severity:** LOW · **perspective:** agent (self-audit) · **tags:** [AI-INTEGRITY] · **task:** TASK-005, TASK-007
- **location:** this file, header and verdict; the commit message of `12f547f`
- **finding:** the report stated "21 findings — 3 HIGH, 16 MEDIUM, 2 LOW" and "16 MEDIUM open". The file
  actually contains 20 findings — 3 HIGH, 15 MEDIUM, 2 LOW — because REQ-101's compiled-dependency issue
  was counted twice (once as a MEDIUM of its own and once inside RVW-033). The state counter
  (`review_findings_open: 16`) inherited the inflated number, and the review commit carries it in its
  message, where it cannot be corrected.
- **status:** fixed — header and verdict corrected; `review_findings_open` recomputed from the file.
- **note:** the failure is the same shape as RVW-001 and RVW-023 — a number typed beside an artefact
  instead of derived from it. Counting findings is arithmetic, and it should be scripted.
