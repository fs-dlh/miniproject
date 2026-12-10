---
gse:
  type: review
  sprint: 4
  branch: gse/sprint-04/integration
  status: draft
  created: "2026-12-10"
  updated: "2026-12-10T16:30:00Z"
  traces:
    derives_from: [TASK-006, TASK-010]
    implements: [REQ-101, REQ-102, REQ-103, REQ-005, REQ-006]
---

# Review — Sprint 4

Review execution: isolated · DA execution: isolated
Seven independent reviewers. Delta: `main..gse/sprint-04/integration` (16 files, +396/−61). Evidence: TCP-009
(30 passed, 91 %), the four deploy-check refusals.

**20 findings — 4 HIGH, 14 MEDIUM, 2 LOW.**

The theme is single and uncomfortable: **the deploy was deferred, and the deferral was recorded in one artefact
out of five.** Everything else follows from artefacts that kept describing a sprint that did not happen.

## HIGH

### RVW-053 — the deferral was never propagated
- **severity:** HIGH · **perspective:** devil-advocate, requirements-analyst · **tags:** [AI-INTEGRITY] · **task:** TASK-010
- **location:** `reqs.md:134,142,144,189`; `.gse/plan.yaml:4-7`; `docs/dashboard.html:80-98`
- **finding:** REQ-103 got the deferral; REQ-101 criterion 2 did not, although the cancelled deploy was its only
  verifier. The file still says *"criterion 2 is no longer deferred"*, *"observed at the first deploy in this
  sprint"*, and traces it to TASK-010. `plan.yaml` still states the sprint goal as that deploy, still lists
  TASK-010 as **order 1**, still reports `remaining: 2`. The dashboard renders **8 of 10 tasks, "70 % complete", no
  deferred bucket**. A reader — or the next agent — concludes ARM64 c2 is being closed this sprint. It has been
  unobserved since sprint 2.
- **suggestion:** give REQ-101 c2 the same explicit `deferred` wording, drop TASK-010 from `plan.yaml.tasks`, add a
  Deferred bucket to the dashboard, and fix the matrix rows.
- **status:** fixed · **resolution:** REQ-101 c2 carries `Delivery: deferred 2026-12-10`, `Measurement` says "not observable yet", the trace says "no verifier — deferred with TASK-010", and the matrix rows for REQ-101/REQ-103 say deferred. `plan.yaml` no longer lists TASK-010 as a task, its goal is rewritten, budget 1/3.

### RVW-054 — REQ-103 carries two `Status:` bullets, the second outside the enum
- **severity:** HIGH · **perspective:** requirements-analyst, devil-advocate · **tags:** [AI-INTEGRITY] · **task:** TASK-010
- **location:** `docs/sprints/sprint-04/reqs.md:167,176`; also `REQ-102` has two `Changed:` lines (`:151,154`)
- **finding:** `**Status:** approved` **and** `**Status:** **deferred** (2026-12-10)`. `deferred` is not in the
  canonical enum (`draft | reviewed | approved | retired`). Any parser takes the first, wrong one — and this is the
  exact P15 state-integrity violation the project has been auditing others for. The matrix row still credits
  `TST-020 + deploy` while REQ-103's own Measurement says TST-020 "is **not** evidence for this requirement".
- **suggestion:** one `**Status:** approved`; express the deferral as a non-lifecycle field, with a DEC; fix the
  matrix row.
- **status:** fixed · **resolution:** REQ-103 has one `Status: approved`; the deferral moved to `Delivery: deferred 2026-12-10`. REQ-102's duplicate `Changed:` removed. Matrix rows corrected. **The dashboard still has no deferred bucket — that is a plugin gap, recorded in compound, not patched here.**

### RVW-055 — TST-034 is satisfied by a comment
- **severity:** HIGH · **perspective:** test-strategist (also code-reviewer, devil-advocate) · **task:** TASK-006
- **location:** `tests/test_policy.py:86-91`
- **finding:** `tst not in tree` is a substring test over every `.py`/`.sh` file, so an id **in a comment** counts.
  Proven against history: at `ac573b7`, `tests/e2e/deploy_check.sh` **did not exist**, and TST-034 was still green —
  the only `TST-033` in the tree was the comment *"(TST-033 arrives with the deploy)"*. Declaring `### TST-037` with
  a `# TODO TST-037` comment anywhere satisfies the gate with no test written. RVW-019 asked for coverage a grep
  cannot fake; this gate certifies the grep.
- **suggestion:** require a definition (`^def test_TST_0NN_`), exclude comment lines, and add a negative control.
- **status:** fixed · **resolution:** TST-034 now requires a **definition**: a `def test_TST_NNN_…` name, a comment within 3 lines above a `def test_…`, or a `.sh` suite header. A comment alone no longer satisfies it. Manifest moved to `pyproject.toml → [tool.gse] declared_tsts`.

### RVW-056 — TST-034 skips in the image build, and three artefacts disagree about what CI runs
- **severity:** HIGH · **perspective:** architect, devil-advocate · **task:** TASK-006 · **location:** `tests/test_policy.py:61`, `design.md:72`, `test-strategy.md:39`, DEC-008
- **finding:** `docs/` is in `.dockerignore`, so inside the image build TST-034 takes its own
  `pytest.skip("docs/ is excluded…")` branch — it **never runs where the deployment gate runs**, and `design.md`
  claims it does ("it runs in the image build"). Meanwhile DEC-008 says the build runs **30** tests, the strategy
  says **27**, and reality is **29 passed + 2 skips**. TST-027 hit this same exclusion in sprint 3 and was fixed by
  moving its source into `pyproject.toml`; TST-034 repeats it in the harder direction, skipping instead of failing.
- **suggestion:** either ship the file it needs or stop claiming it runs in CI; state one derived count.
- **status:** fixed · **resolution:** TST-034 reads the manifest that ships, so it runs in the image; TST-037 (new) checks manifest ↔ strategies and skips with a stated reason where `docs/` is absent. Counts derived from a real `docker build`: 32 collected, 30 passed, 2 skipped, 90.83 % — DEC-008 and the strategy now carry that one number.

## MEDIUM

### RVW-057 — the `planned` exemption is dead code
- **perspective:** test-strategist · **task:** TASK-006 · **location:** `tests/test_policy.py:70-81`
- `current_sprint` parses as `"4"`, the directory as `"04"` — `"04" == "4"` is always false, so the exemption never
  applies. It fails closed today; the first legitimately-planned TST will fail, and the "current sprint only"
  guarantee is unverified because the branch is unreachable. **Fix:** compare integers, and test both directions.
- **status:** fixed · **resolution:** the exemption is **gone**: the rewritten TST-034 reads the shipped manifest and never parses `.gse/status.yaml`, so there is no string comparison left to be wrong. Verified by the assertion in the fix commit that `planned` no longer appears in the file.

### RVW-058 — TST-035 and TST-036 are declared in no strategy
- **perspective:** requirements-analyst, test-strategist · **task:** TASK-006 · **location:** `test-strategy.md`, `reqs.md:108`
- Two tests exist and are named, with no `### TST-NNN` block, no `Validates:`, no level, no Given/When/Then;
  REQ-005's `tested_by` does not list TST-035. `TASK-006 implements REQ-005` therefore has no declared verifier —
  and RVW-018 (an unasserted boundary) is being closed by an undeclared test. TST-034 only checks
  declared ⊆ tree, never tree ⊆ declared. **Fix:** declare both, add TST-035 to REQ-005, add the reverse check.
- **status:** fixed · **resolution:** TST-035 and TST-036 now have `### TST-NNN` blocks (level, Validates, Given/When/Then), are in the manifest, and TST-035 is in REQ-005's `tested_by`. TST-037 keeps manifest and strategies in step.

### RVW-059 — REQ-006 scores 0 of 3 criteria verified, and the matrix implies otherwise
- **perspective:** requirements-analyst · **task:** TASK-006 · **location:** `reqs.md:126,201`
- The card's purpose is `Must` with `tested_by (—)` on **all three** criteria; the Quality Coverage matrix names
  only "c2 has no verifier yet", implying c1 and c3 are covered. No test exercises a native install. **Fix:** state
  "0/3 — verifier arrives with TASK-004", or raise an acceptance DEC.
- **status:** fixed · **resolution:** REQ-006 carries `Delivery: 0 of 3 criteria verified`, and the matrix row says `0/3 — none`.

### RVW-060 — `design.md` says the sprint changed nothing to the app
- **perspective:** architect · **task:** TASK-006 · **location:** `docs/sprints/sprint-04/design.md:15,22`
- It asserts "Nothing to the app" and "Architecture… unchanged", while the delta adds `app/validation.py`, removes
  ~40 lines from `main.py`, and creates the edge `seed → validation → db`. No DES- supersedes DES-001's
  "validation lives in the routes layer"; the carried diagram has no `validation` node. The move was Inform-tier
  during PRODUCE and appears in no decision record. **Fix:** a DES- for the layer and an updated diagram.
- **status:** fixed · **resolution:** `design.md` opens with "one component to the app, two to the evidence layer" and **DES-008** records `app/validation.py`, its dependency order and its supersession of DES-001's "validation lives in the routes".

### RVW-061 — DEC-008 is Tier: Inform, and its Context is factually wrong
- **perspective:** architect · **task:** TASK-010 · **location:** `.gse/decisions.md:246`
- It claims *"no decision recorded it"* — **DES-004 in sprint 3 recorded exactly this exclusion**, same mechanism,
  same consequence. And DEC-008 governs what every future sprint's gate verifies, with a 1-year horizon, which the
  P7 composite rule escalates to Gate; DEC-007, with a smaller blast radius, *was* Gate. **Fix:** retier, or rewrite
  the Context as a placement correction and downgrade the Type.
- **status:** fixed · **resolution:** DEC-008 retiered to **Gate** with `Status: proposed — awaits the user's explicit acceptance at DELIVER`, and its Context now says the exclusion is DES-004 (correcting the false "no decision recorded it"). **Pending: your acceptance.**

### RVW-062 — `clean_recipe` is an opt-in call, not a choke point
- **perspective:** architect · **task:** TASK-006 · **location:** `app/validation.py:4`, `app/db.py:97,129`, `app/main.py:166`
- `db.add_recipe(s)` still accept any dict, so "every row is normalised" holds by convention at two call sites and a
  third writer reintroduces RVW-017 verbatim. The `create_app()` side effect that motivated the extraction is still
  there — the suite creates `./data/app.db` at import. And `validation → db` exists only for `db.lines()`.
  **Fix:** enforce at the write path, or a policy test; move `create_app()` out of module scope.
- **status:** fixed · **resolution:** partial — `lines()` moved to `app/text.py`, so `validation` no longer depends on `db` and DES-008 states the order. **Not fixed:** `create_app()` still runs at import in `app/main.py` (uvicorn `--reload` needs the module-level `app`); recorded for the next sprint rather than half-done.

### RVW-063 — the deploy contract is stated three ways and none matches the script
- **perspective:** code-reviewer, architect · **task:** TASK-010 · **location:** `reqs.md:174`, `design.md:43`, `tests/e2e/deploy_check.sh`
- REQ-103 names `deploy_check.sh --base "$PUBLIC_URL"` — **no such flag**; the URL check runs first, so the operator
  only ever sees "PUBLIC_URL is not set". It also says "added through the browser" while phase 1 uses `curl`.
  `design.md` says phase 2 "asserts the marker is gone"; the script prints a WARN and exits 0. **Fix:** one contract,
  matching the shipped interface.
- **status:** fixed · **resolution:** REQ-103's Measurement now gives the exact working invocation (`PUBLIC_URL=… add`, then `MARKER_ID`/`MARKER … verify`); no `--base` flag anywhere. design.md's interface table matches the script, including that a failed delete now fails.

### RVW-064 — the delete is unconditional and the id unvalidated
- **perspective:** ux-advocate, security-auditor · **task:** TASK-010 · **location:** `tests/e2e/deploy_check.sh:88`
- It deletes `MARKER_ID` **before confirming that id is the probe**, on a live public instance. In the exact failure
  REQ-103 exists to detect (the redeploy wiped `/data`), ids restart at 1 and a stale `MARKER_ID` points at a real
  recipe — silently deleted, while the script reports PASS/FAIL about survivability. `MARKER_ID=../../recipes/7`
  also reaches another endpoint. **Fix:** numeric check, identity check before deleting, and never delete when
  `survived=0`.
- **status:** fixed · **resolution:** `MARKER_ID` is validated as numeric; the delete happens only after the row is proven to carry **this** marker, and the failure path explicitly does **not** delete an unproven id.

### RVW-065 — the survival check matches a constant string
- **perspective:** security-auditor, code-reviewer, test-strategist · **task:** TASK-010 · **location:** `deploy_check.sh:80-85`
- `grep -qF "GSE probe"` matches *any* probe run, on a publicly writable instance where anyone can plant that
  string. A stale id then reports **PASS while the real marker is gone** — a false green on the one property
  nothing else observes. **Fix:** carry the exact title from phase 1 and match it.
- **status:** fixed · **resolution:** phase 1 prints `MARKER` (the exact title) and phase 2 matches it with `grep -F`; the constant prefix is no longer evidence.

### RVW-066 — `set -e` swallows transport failures and skips the cleanup
- **perspective:** code-reviewer · **task:** TASK-010 · **location:** `deploy_check.sh:50,80`
- `code="$(fetch …)"` is a plain assignment, so a TLS/DNS/timeout error aborts before `fail` prints and **before the
  delete** — leaving the marker on the public instance, contradicting the comment that says a failed check leaves no
  debris. **Fix:** guard the call sites, add `--max-time`.
- **status:** fixed · **resolution:** `fetch_or_fail` turns a transport error into a reported failure, every curl has `--max-time`/`--connect-timeout`, and a trap removes the marker on a failed run.

### RVW-067 — the host guard is a blacklist, and it leaks
- **perspective:** security-auditor · **task:** TASK-010 · **location:** `deploy_check.sh:25-41`
- `100.64.0.0/10` (every Tailscale address, i.e. the most likely way to reach a LAN box) is not `private`, so it
  **passes**; so do NAT64 prefixes for `127.0.0.1` and `10.0.0.1`. **Fix:** require `ip.is_global and not
  ip.is_reserved` over all resolved addresses.
- **status:** fixed · **resolution:** the guard is now a whitelist: `is_global and not reserved and not multicast` over **all** resolved addresses. Verified: `100.100.100.100` (Tailscale range) is now refused.

### RVW-068 — an interrupted phase 1 leaves debris on the public demo
- **perspective:** ux-advocate, security-auditor · **task:** TASK-010 · **location:** `deploy_check.sh:65`
- The marker is only removed by phase 2, run later, by hand. A failed deploy or an abandoned session leaves a
  `GSE probe …` recipe in the list real users see, with no record on disk and no `clean` phase. **Fix:** write the
  id to a state file, add a `clean` phase, delete on failure.
- **status:** fixed · **resolution:** a `clean` phase removes an abandoned marker with the same identity check, the EXIT trap cleans up after a failed run, and a non-404 after deletion is a hard failure.

### RVW-069 — "1 skipped" is not cosmetic: 68 cases collapse into one line
- **perspective:** devil-advocate · **task:** TASK-006 · **location:** `TCP-009:41-44`
- Module-level `pytest.importorskip` collapses the entire visual module into a single skip in any environment without
  the group — **including the image build's configuration**. If the group ever vanishes from a developer checkout,
  68 checks for REQ-002 c4 disappear and nothing fails. TCP-009 called it cosmetic. **Fix:** reclassify, and consider
  collection-time error instead of skip.
- **status:** fixed · **resolution:** TCP-009 now says **not cosmetic** and records the 68-cases-into-1-skip mechanism.

### RVW-070 — the seed validates before it checks emptiness
- **perspective:** code-reviewer · **task:** TASK-006 · **location:** `seed.py:70`
- On a populated database with an invalid fixture, `checked_recipes()` raises before the no-op path, so a re-run
  aborts with `SystemExit` instead of saying "already holds recipes" — and `SystemExit` escapes `main()`'s exit-code
  contract (exit 1 instead of 2). **Fix:** count first, validate only when there is something to write.
- **status:** fixed · **resolution:** `seed()` counts first and validates only when there is something to write, so a bad fixture on a populated database is a no-op and `main()` keeps its exit-code contract.

## LOW

### RVW-071 — the seed's error message leaks an internal key
- **perspective:** ux-advocate · **task:** TASK-006 · **location:** `seed.py:64`
- `demo recipe #1 is invalid: title_required` — the rest of the product says "Title is required." in three
  languages. **Fix:** translate at the boundary, show the offending value.

### RVW-072 — "proven" and "pass" with no recorded campaign
- **perspective:** devil-advocate · **task:** TASK-010 · **location:** `.gse/backlog.yaml:126`, `test-strategy.md`
- The backlog says "four host guards proven" and the strategy says "the four refusals pass"; **no TCP in
  `test-reports/` contains that run**. TST-033 has no campaign at all. (Two reviewers did execute the refusals and
  they pass — but the project's own rule is that a claim cites a campaign.) **Fix:** record a TCP, or downgrade the
  wording.

## Rebuttal — one finding the record should not carry

**"`design.md` is absent from the branch delta"** (requirements-analyst, MEDIUM): true but harmless. The file was
committed to `main` as `2cbbffd`, *before* `gse/sprint-04/integration` was cut, so it is present in the delivered
tree and absent only from the branch diff. Verified with `git cat-file -e main:docs/sprints/sprint-04/design.md`.
Not raised as a finding.

## Test campaign summary

| Campaign | Scope | Result |
|---|---|---|
| TCP-009 | pytest, 30 tests | **30 passed** (reproduced by two reviewers), 91 % coverage |
| — | TST-033 refusals | pass on execution (two reviewers) — **no campaign recorded** (RVW-072) |

Regression: 30 passed / 91 % — identical to TCP-009; no cross-sprint regression.

## Verdict

The four HIGHs are fixed and re-verified. RVW-053 and RVW-054 were the same defect from two sides — a deferral written into prose
but not into the fields a gate reads, and an out-of-enum `Status:` I wrote myself. RVW-055/056 mean the sprint's one
new structural guard is both fake-able and absent from CI. **14 MEDIUM and 2 LOW findings open.**
