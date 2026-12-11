---
gse:
  type: compound
  sprint: 6
  branch: gse/sprint-06/integration
  traces:
    derives_from: [PLN-005, TASK-015, TASK-018]
    implements: [REQ-007, REQ-104, REQ-103]
    decided_by: [DEC-019, DEC-020, DEC-021, DEC-022, DEC-023, DEC-024, DEC-025, DEC-026]
  status: draft
  created: "2026-12-11"
  updated: "2026-12-11"
---

# Capitalization — Sprint 6

> **Alignment report:** [alignment.md](alignment.md) — requirements ↔ tests check and next-sprint carry-over,
> written by `/gse:compound` Step 4.5 — Sprint Consolidation (Full mode).

> **How to read this file.** Every number, id and quotation below comes from an artefact in this repository,
> named inline. Where a figure could not be reproduced, it says so. Two figures were re-measured during this
> activity rather than quoted: the canonical suite (`uv run --frozen pytest -q` → **49 passed, 68 deselected,
> 24.26 s, 334/368 = 90.76 %**, which reproduces `release.md:64-65`) and the traceability check (below,
> *Axe 2* M5 and `alignment.md`).

---

## Axe 1: Project Capitalization

_What was learned during this sprint that improves future production._

### What Went Well

| Item | Impact | Reusable? |
|---|---|---|
| **The intake answered the request before the requirements did.** `INT-002` states up front that one of the four end-user requests *already works* ("Search by ingredient": `instr(search_text, …)` already matches ingredients, `REQ-002` c2) and that another is *a data-model migration, not a feature* (costing) | a point was not spent re-implementing search; the fourth request got a design answer (DEC-023…025) instead of a sprint | Yes — see pattern 6 |
| **Three quality passes ran before any code existed and all three found real defects.** REQS' independent pass: 2 HIGH + 3 MEDIUM; DESIGN's security pass: 2 HIGH + 2 MEDIUM, which produced the DEC-014/024/025 amendments (bounds extended to the three new tables, prices refused-not-coerced, schema-level alias uniqueness); PREVIEW's UX pass: 4 MEDIUM + 1 LOW (`plan.yaml:52-67`) | the design that shipped had already been attacked once, and `REQ-104` c4's unreachable shape was found *by a test*, not by a user | Yes — the passes were cheap because the artefact was small |
| **The review split its own findings into behaviour (10) and evidence (9) and refused to call the split convergence** (`review.md:31-43`) | the sprint's central claim — that each sprint adds "a layer of claims whose verifiers are one level weaker" — is stated in the review itself, not discovered afterwards | Yes — see pattern 3 |
| **Five [AI-INTEGRITY] findings, and one of them corrected a measurement, not a sentence.** RVW-115: the "before" container in `TCP-016`'s table was created *after* the fix and passed the probe; the 404 belonged to `7ddc3cd`, a build with no TCP at all | a wrong causal claim in the deploy record was replaced by a provenance chain (`TCP-016:60-63`), with the wrong table left visible | Yes — see best practice 2 |
| **Most blocking findings bought a verifier, not a paragraph.** RVW-101 → the 21-lines-in-one-value test (`tests/test_propose.py:150-155`); RVW-103 → `TST-042b` asserting `normalise()` by equality; RVW-105 → one render budget for complete *and* partial lists; RVW-111 → `INSERT … WHERE (SELECT COUNT(*)) < cap` (`app/db.py:81-95`) | the fix pass changed what can fail, which is the only durable kind of fix. The exceptions are exactly the record findings (RVW-104, RVW-110, RVW-113), whose remedy is a file edit rather than a test — and three of those were half-applied (*What Could Be Improved* 3) | Partly — a record finding needs a check of its own, or it closes on a commit message |
| **The release's test figure is reproducible.** `release.md:64-65` claims 49 passed / 90.76 %; re-running the canonical command today gives exactly that | the last number in the sprint that could be checked independently was checked | Yes |

### What Could Be Improved

| Item | Root Cause | Action |
|---|---|---|
| **A requirement was written to describe the code, and approved as if it were a spec** — RVW-117: `REQ-007` c6's closed unit list did not sanction the eight forms `UNITS` implements (`mg cl dl pinches clove cloves can cans`) nor the two articles (`any one`), and c3 said partials are "**always listed**" while `REQ-104` c5 caps them at 25 — rewritten to "always counted … at most 25 rendered" before delivery (`reqs.md:159`, RVW-117) | the closed list was drafted against the normaliser rather than against the data; no step compares an enumeration in a requirement to the implementation, or the implementation to the enumeration | the requirement now states one rule set in both places ("with a reason per form") — but the *check* is missing: see methodology proposal **MU-5** |
| **Four verifiers could not fail on the defect they existed to catch** (RVW-103, 106, 108, 109 and LOW RVW-114): a no-op `normalise` passed `TST-042`; replacing the two-key sort with one global sort left `TST-041` green; a key missing from all three dictionaries was never in `TST-043`'s key set; nothing measured the cap | every fixture was built from the code's happy path, and the assertions were existence assertions ("the recipe appears", `"more" in res.text`) rather than equality or exact-count assertions | the remedy that worked was *equality plus a negative control* (`normalise("1 pinch of salt") == "salt"`, and `1 tablespoon of honey` must **not** match). Write that into the test strategy as the shape for every `normalise`-like unit |
| **The fix pass reintroduced exactly the class it was fixing, three times.** (i) `TST-044c` certifies "the store at its cap answers within the bound" with `assert worst < 2.0` (`tests/test_propose.py:203`) while a comment claims the 500 ms figure was measured separately; `reqs.md:279` then prints **"REQ-104 c1–c2 ✅ (TST-044c: 5000 recipes, max of 5 runs, under 0.5 s)"** and `:290` repeats it, while `:251` and `:270` of the *same file* say "**c1–c3 unverified / unmeasured**". (ii) RVW-111 had two remedy clauses; the atomic insert shipped, the clause "state the truncation on the page when `len(rows) == limit`" did not — and `READ_LIMIT = 2000` (`app/propose.py:28`) against `MAX_RECIPES = 5000` means that at the designed cap the oldest **3 000** recipes are never read, so `REQ-007` c3's "partial matches are **always counted**" is false above 2 000 matching rows and the page's "and N more" counts only rows inside the read. (iii) RVW-113 asked for three things — re-run the Quality Coverage matrix for sprint 6, mark `REQ-104` c1–c3 **unverified**, and fix two strategy lines; the ✅ replaced "unverified", the matrix note still reads "carried from sprint 5", and both strategy lines still claim "20 × `MAX_FIELD` is refused `400`" (`test-strategy.md:29,58`), which `TCP-015:45-50` refutes | a finding is marked `fixed` when a commit touches it; nothing re-reads the finding's remedy clause by clause, and the fix commit was itself unreviewed (sprint 5 made the same observation about `count_recipes`) | the half-remedies are named in *Technical Debt* below; the two strategy lines are repaired at carry-over in `sprint-07/test-strategy.md` and flagged there. Proposal **MU-4**: FIX records `remedy_applied: [clause numbers]`, unless the finding is re-opened |
| **An unreviewed build served the public URL** (RVW-116, deviation b): `bb9e117` went live between `09:57:45Z` and `09:58:35Z` and was reviewed after it, with five HIGH findings open (`TCP-016:27-28,36`) | DELIVER and DEPLOY are separate activities and nothing binds what is deployed to what was reviewed; the tag `v0.1.3` described a build nobody was running | proposal **MU-2**: a deploy either lands on a delivered tag or its record carries `deployed_while_unreviewed: <commit>` — and the release note repeats the line |
| **An ATDD red-test commit made `main` undeployable** (deviation a): six acceptance tests for TASK-015 were committed red at `4c806f2`, the image build runs the suite as its gate, TASK-018 was planned first — so the first deploy failed (`deployment aidhfkb0`, rolled back, `TCP-016:67-70`) | the sprint was ordered by *risk* (the demo was wrong) while the build gate orders it by *state* (no red tests) | proposal **MU-1**: PLAN computes the ordering constraint for any sprint containing a deploy — no red test may exist when the deploy task runs |
| **`plan.yaml`'s budget block contradicts the sprint.** `budget: {total: 3, consumed: 0, remaining: 3}` (`plan.yaml:30-33`) while `plan-summary.md:16` says "3 pts (3 consumed, 0 remaining)" and `status.yaml:59` scores `complexity_budget: 0.0` for 3 of 3 spent | `budget.consumed` is written by no activity; DELIVER wrote the summary and the health dimension, not the plan | a stale budget field is not cosmetic: `velocity_points` reads it (sprint 5's `plan-summary.md:65` cites it). Proposal **MU-7** |
| **The review's own arithmetic is wrong inside the finding that criticises self-graded counts.** RVW-118 compares "42 findings across two sprints (28 + 14)" and "this sprint's 14" (`review.md:241-244`) with a sprint that has **19** findings (`review.md:23`). 14 is 19 − the 5 `[AI-INTEGRITY]` findings — so the comparison sets sprint 6's non-AI count against sprint 5's all-in 28, and the "the count halved" conclusion rests on it | the DA counted one section's headings and the orchestrator counted the whole file; nobody recomputed | proposal **MU-8** |
| **The record disagrees with itself about how many findings are open and how many were fixed.** `release.md:66`: 1 LOW open, 18 of 19 fixed; `review.md:187-194`: RVW-114 carries no `status:` bullet, so its state is inferable only from the release. `status.yaml:67`: `review_findings_open: 0`. `backlog.yaml:204,279`: `review_findings_fixed: 19` (TASK-015) + `6` (TASK-018) = **25** for 18 fixes. Commit `0d2223d`'s subject: "sprint 6 review at zero" | five writers typed five counts and none is derived from the artefact it summarises; the one finding whose state is unstated is the one everyone counts differently | proposal **MU-7**, and one rule: the close count is derived from `review.md` by a script, never typed |
| **The approved preview states the ranking rule backwards.** `preview.md:123-124`: "the shorter ingredient list wins, so a two-ingredient recipe outranks a five-ingredient one" — `REQ-007` c3 orders complete matches by ingredient count **descending** and the code does `complete.sort(key=lambda r: (-r["used"], …))` (`app/propose.py:96`) | the wireframe above that sentence (Pancakes, 3 ingredients, before Crêpes, 2) agrees with the code; only the prose is inverted, so a reviewer reading the picture saw nothing wrong | one-line correction at sprint 7, **or** an `OQ` if the user actually wanted shorter-first — the user approved this sentence, and that is the part that must not be quietly overwritten |

### Process Deviations (Lessons Learned)

The sprint's six named deviations, plus three more the artefacts support, each with what the methodology
expected, what actually happened, and the corrective action.

| # | Deviation | Methodology expected | What actually happened | Corrective action | Source |
|---|---|---|---|---|---|
| a | **An ATDD red-test commit made `main` undeployable** | `config.yaml → testing.strategy: auto` commits the acceptance test first, red, then the code; `/gse:produce` Step 3.1 | six acceptance tests for TASK-015 were committed red (`4c806f2`); the image build runs the suite as its gate (`Dockerfile ARG TEST_CMD`); TASK-018 was planned first, so deployment `aidhfkb0` failed and Coolify rolled back. The order was swapped mid-sprint (`plan.yaml:116-121`) | no rule in the methodology orders a sprint in which a red test and a deploy coexist. **MU-1** proposes the constraint at PLAN: a deploy task is scheduled after the last feature's green, or the build gate is documented as exempt for that commit | `TCP-016:67-70`; `plan.yaml:116-121`; `backlog.yaml:250-254` |
| b | **An unreviewed build served the public URL** | P6/P16: what a claim describes is what was reviewed; DELIVER follows REVIEW | `bb9e117` was built and deployed by the first of the two deployments `TCP-016` records (`duypzu…`, `09:57:45Z → 09:58:35Z`; `TCP-016:36`), and the review that found 7 HIGH was committed later as `fdd2486` — the URL served code with five HIGH findings open. `release.md:111-113` says so plainly, and the release is the *reviewed* build, not the deployed one | the deploy was not the defect; deploying a commit that is not a delivery was. **MU-2** | `TCP-016:23-28`; `release.md:111-113`; RVW-116 |
| c | **The `e2e container` level ran zero times, second sprint** | the strategy lists four levels and the container level is the only one that observes restart/redeploy/RSS in the shipped shape (`test-strategy.md:84`) | `docker pull` still fails on the local credential helper (`error getting credentials … gpg: public key decryption failed`); the *claims* were observed on the course host by `TST-033`; the **level** did not run. DEC-026 refuses, for the second time, to count `TCP-016` as the container level | DEC-026 sets the same rule DEC-020 sets for REQ-006: schedule `TASK-011` in sprint 7 or retire the level with a DEC — no third deferral | DEC-026; `release.md:76`; `TASK-011` (`backlog.yaml:81-101`) |
| d | **The delivery merge is a no-op, second sprint** | P12: `gse/sprint-NN/integration` merges into `main` with a `--no-ff` merge commit, and a `gse-backup/` tag marks the rollback point | `6421c10` has **one parent** (`git rev-list --parents -n 1 6421c10`); `main` was fast-forwarded after every activity, so the delivery commit is a records-only commit (8 files: backlog, decisions, plan, status, dashboard, plan-summary, release, the visual TCP) on top of all the sprint's code. The backup tag `gse-backup/sprint-06-pre-main-merge` resolves to `f6fb0b2` — the delivery commit's parent, which **already contains every line of sprint-6 code**. It is a rollback point for the record commit only, not for the sprint | DELIVER should detect `main == integration` and *say* it, and tag after the delivery commit rather than before it; P12's boundary assumes divergent histories this project does not produce | `git rev-list --parents`; `git diff --name-status f6fb0b2 6421c10`; `git rev-parse gse-backup/sprint-06-pre-main-merge` |
| e | **REQ-006 deferred a third time** | DEC-010 accepted the gap for sprint 5 only, with a review trigger naming sprint 6 | sprint 6 spent its three points on TASK-018 (1) and TASK-015 (2); `REQ-006` remains **0 of 3**, no verifier exists, and it is `Must` — the card's own purpose (`reqs.md:128-144`). DEC-020 records the deferral *and* binds sprint 7: deliver `TASK-004` or retire the requirement | the binding is the right response and it is the only governance in this sprint that worked (see Axe 2, T5). Sprint 7 planning reads `alignment.md`, whose `AUD-001` names the same gap for the third sprint | DEC-020; `reqs.md:138`; `alignment.md` (§ Requirements ↔ Tests) |
| f | **A record was written wrong and corrected** | P16's DA pass exists to catch claims the record cannot support | `TCP-016`'s before/after table attributed the 404 to the container created *after* the fix; the DA caught it (RVW-115). The correction kept the wrong table visible and added `fix_deployed` plus a provenance note for `7ddc3cd` | keep the shape: a correction is an amendment with the original still readable, never a rewrite. It worked | RVW-115; `TCP-016:60-63` |
| g | **`collect` and `assess` skipped — third sprint running** | Full mode opens with COLLECT > ASSESS > PLAN | PLAN was invoked directly; `INT-002` (the intake) and sprint 5's `alignment.md` stood in (`plan.yaml:89-97`, "Third sprint running with this substitution — recorded, not smoothed over") | a skip by substitution has now cost three sprints of external inventory. **MU-9** proposes a skip budget: twice, then it is a decision with a DEC | `plan.yaml:89-97`; `plan-summary.md:29` |
| h | **The at-cap measurement promised at DELIVER never ran, and the final suite has no campaign record** | `test-strategy.md:60-61`: "The 5000-row measurement runs at DELIVER"; §6.3: every canonical run leaves a TCP | DELIVER's evidence is `TCP-016` (deploy) and `TCP-017` (visual). The only pytest campaign is `TCP-015` (46 passed at `c15bcc4`, *before* the fixes). `release.md:64-65` quotes **49 passed / 90.76 %**; no TCP holds that run — it is reproducible (I re-ran it today) but it was never recorded. The at-cap number survives only in a code comment (`tests/test_propose.py:201-203`) | **MU-3**: FIX closes with a canonical run and a TCP, and a release note may not quote a test figure that no TCP holds | `TCP-015:17-19`; `release.md:64-65`; `test-strategy.md:60-61`; my run 2026-12-11 |
| i | **`REQ-104` c1–c2 were marked ✅ in a file that says unmeasured, by the fix for the finding that said unmeasured** | a requirement's evidence claim is a claim like any other and must be attributable to a run | RVW-113's remedy was explicit: "mark `REQ-104` c1–c3 **unverified**". The fix did it in two places (`reqs.md:251,270`) and the opposite in two others (`:279,:290`), citing a test whose assertion is `worst < 2.0` s on the test client, not `< 500 ms` on the course container — which is what c1 says and what c2 requires to be recorded | treat a ✅ printed beside an unmeasured row as a HIGH finding of its own class (**MU-6** adds the deterministic check) | RVW-113; `reqs.md:251,270,279,290`; `tests/test_propose.py:178-203` |

### Patterns Discovered

_Reusable patterns, techniques, or approaches worth remembering._

1. **A closed enumeration is a requirement; an open one is a bug.** `REQ-007` c6 lists exactly the units it sanctions, and the deliberate *absence* of `tablespoon` is the load-bearing part: "a rule that guesses is worse than one that misses" (`reqs.md:167-170`). The corollary learned the hard way: the list must be written **from the data**, and it must be tested by a negative case (`1 tablespoon of honey` must not match). RVW-107 and RVW-117 are the same defect at two moments.
2. **A fixture that cannot distinguish the keys tests nothing.** `TST-041`'s `flour/milk/eggs/onions` fixture produced the same order under three different sort keys, so one global sort would have passed it (RVW-106). The general form: for each property the test claims, build the fixture so that *violating* the property changes the observable. One partial with more used ingredients than a complete one would have done it.
3. **A verifier is one level weaker than its claim unless it shares the claim's unit, population and environment.** `REQ-104` c1 claims 500 ms at 5000 recipes *on the course container*; `TST-044c` asserts `< 2.0 s` *on the TestClient*. Both are honest statements; the ✅ printed from the second for the first is not. This is the sprint's own thesis (`review.md:41-43`) applied to its own fix.
4. **Order the sprint so that no commit leaves `main` undeployable.** Where the image build runs the suite as its gate, a red acceptance test and a deploy task are mutually exclusive in time. Either the deploy comes last, or the red commit is not on the line the build watches.
5. **A half-applied remedy is a false "fixed".** RVW-111 had two clauses; the code half shipped, the user-visible half did not, and the finding says `fixed`. RVW-110's second half ("update the overview in the same sprint") also did not land: sprint 6's component diagram and dependency sentence have no `app/propose.py` (`design.md:54-90`). Read the remedy as a checklist.
6. **Intake before formalisation, and say what already exists.** `INT-002` opens by naming which request is already satisfied and which is a migration. Both statements changed the sprint's shape before a requirement was written. Cheap, and it is the only place where "we do not need to build this" can be said without losing face.
7. **Words carry the result; glyphs decorate.** The proposal page announces "you have everything" / "missing 2: beurre · bouillon" with the `✓`/`◐` at `aria-hidden` (`preview.md:69-73`) — one fact, one encoding, readable by a screen reader. Worth copying to every status display.
8. **Supersede the record; never edit it** (carried from sprint 5, exercised again). `TCP-016` keeps the wrong table and adds a correction below it. A rewritten record describes an event that did not happen.

### Best Practices Confirmed

1. **State the contradiction instead of picking the comfortable side.** `reqs.md:27-36` opens with "Carry-over repairs and facts, stated rather than silent", including a restored `Must` bullet whose absence had made an audit check blind. The same discipline is what makes `review.md:25-29` readable: it says what was verified *and against what*.
2. **A correction carries its provenance.** `TCP-016` names the build each half of the table came from (`7ddc3cd` vs `bb9e117`), the command and the timestamp. Sprint 5's ordering invariant said *when*; this says *which build*, which is the part that failed.
3. **Refuse a weaker level as substitute evidence, every time.** DEC-018 refused `TCP-013` as the container level in sprint 5; DEC-026 refused `TCP-016` in sprint 6, for the same reason, and wrote down that the ledger would otherwise lie. The refusal is now the project's most consistent habit.
4. **Re-run before quoting.** The release's `49 passed / 90.76 %` matched a fresh run; the sprint's own `TCP-015` (46) did not, because it predates the fixes. The rule that falls out: a number in a release note must be re-produced at close, not copied from the last campaign.
5. **Name the excluded alternative in the decision** (DEC-019…026 all do, and DEC-020 excludes *retiring* REQ-006 with a reason that is still true). It is what makes a deviation auditable.

### Technical Debt

| Debt item | Impact | Remediation |
|---|---|---|
| `READ_LIMIT = 2000` vs `MAX_RECIPES = 5000`: at the designed cap the oldest 3 000 matching recipes are never read, and the page's "and N more" counts only rows inside the read (`app/propose.py:28`, `app/main.py:146`) | `REQ-007` c3's "partial matches are **always counted**" is false above 2 000 matching rows; RVW-111's page-note clause is unimplemented. Not observable today (tens of rows), silently wrong at the cap | either state the truncation on the page when `len(rows) == READ_LIMIT`, or raise the read budget and prefilter harder in SQL — then a test with `MAX_RECIPES` rows that all match must see the missing count |
| `REQ-104` c1–c2 marked ✅ (`reqs.md:279,290`) with no run at the cap and no TCP for `TST-044c`; c2 requires the environment and population in the test evidence | a `Should` requirement reads as delivered on a 2 s regression guard in the wrong environment | run `TST-044c` uninstrumented on the course container, record a TCP (population + environment), or mark c1–c2 unverified in `sprint-07/reqs.md` — the seed below carries the claim *and* the contradiction, deliberately |
| Two TSTs exist in the tree and nowhere else: `TST-042c`, `TST-044c` (`tests/test_propose.py:110,178`) are absent from `test-strategy.md` and from `pyproject.toml → [tool.gse] declared_tsts` | `REQ-102` c1 checks declared TSTs have definitions, not that definitions have declarations; a verifier can be born during FIX and never be specified | add both to the sprint-7 strategy and the manifest, or delete them |
| `RVW-114` (LOW) open: `TST-044`'s cap check passes on an empty render and `"more" in res.text` never pins the count | the one open finding of the sprint; it is the same class as the four fixed | `/gse:fix --severity LOW`: assert the exact rendered row count and the omitted number |
| `RVW-113`'s clauses are only partly applied: the Quality Coverage matrix was **not** re-run (`reqs.md:275` still says "carried from sprint 5"), and sprint 6's strategy still claims a request shape that never reaches the app (`test-strategy.md:29,58`) | the sprint's quality summary describes a matrix run for sprint 4; two acceptance statements in the strategy are refuted by the sprint's own campaign | the two strategy lines are repaired at carry-over in `sprint-07/test-strategy.md`; re-running the matrix is a sprint-7 act, and `compound.md` + `alignment.md` are the finding that says so |
| The `e2e container` level, unexecuted for two sprints (`DEC-018`, `DEC-026`) | every sprint inherits a declared-but-unrun level; `TASK-011` is its only owner | schedule `TASK-011` in sprint 7 or retire the level with a DEC (DEC-026's own rule) |
| `preview.md:123-124` states the ranking rule backwards | the artefact the user approved describes behaviour the code does not have | one-line correction, or an `OQ` if shorter-first was intended |
| `status.yaml` `review_findings_open: 0` / `plan.yaml budget.consumed: 0` / `backlog review_findings_fixed: 19 + 6` | three numbers that contradict the artefacts they summarise; the next sprint's velocity math reads the budget field | one writer per quantity (MU-7) |
| `docs/health-history.yaml` has **no sprint-4, -5 or -6 row** (last entry: sprint 3) | the only cross-sprint health consumer stops three sprints back while `release.md:67` quotes 8.1 and sprint 5's compound quotes 8.6 | append the three rows; make the health computation own the file |
| `collect`/`assess` have not run since sprint 3 | no external inventory exists for three sprints; the intake stood in for one sprint only | MU-9, or run them once in sprint 7 |

### Learning Notes Generated

| Note | Topic | Trigger |
|---|---|---|
| — | — | none: `profile.yaml → dimensions.learning_goals: []` and `contextual_tips: false`. No `LRN-` note exists for sprint 6 and none was invented |

---

## Axe 2: Methodology Capitalization

_What worked and what did not in the GSE-One methodology itself this sprint._

**Coach invocation (§2.0):** not performed — `config.yaml → coach.enabled: false` (`:60-61`), unchanged since the project's adoption. There is no `status.yaml → workflow_observations[]` ledger to filter, so §2.7 has nothing to condense. This is the third sprint in which the eight monitoring axes produced no signal (sprint 5 recorded the same as M13); what follows is COMPOUND's own reading of the artefacts.

### Observations Gathered

| Observation | Source (RVW-/DEC-/activity/conversation) | Theme | Severity |
|---|---|---|---|
| **M1 — A red acceptance test and a deploy gate are mutually exclusive orderings, and no activity computes that.** ATDD commits the test first and red; the image build runs the suite; a redeploy task planned first therefore *cannot* run. The contradiction was resolved by hand (order swapped), which is the right fix at the wrong level. | `TCP-016:67-70`; `plan.yaml:116-140` (`process_deviation` alert); `config.yaml:45-51` | T3 | HIGH |
| **M2 — Nothing binds what is deployed to what was reviewed.** `bb9e117` served the public URL with five HIGH findings open; the tag described a different build. DELIVER and DEPLOY are separate activities with no shared precondition. | RVW-116; `TCP-016:23-28`; `release.md:111-113` | T2 | HIGH |
| **M3 — A release note quoted a test figure that no campaign records.** `release.md:64-65` says 49 passed / 90.76 %; the only pytest TCP is `TCP-015` (46, at `c15bcc4`, before the fixes). `/gse:fix` has no step "run the canonical suite and record a TCP", so the last run of the sprint is unrecorded — and it is the one the release quotes. | `release.md:64-65`; `TCP-015:17-19`; my re-run (49 / 90.76 %) | T1 | HIGH |
| **M4 — `fixed` is asserted by a commit, not by the finding's remedy.** RVW-111's remedy has two clauses; the atomic insert shipped, "state the truncation on the page" did not. RVW-110's "update the overview in the same sprint" also did not (no `app/propose.py` in `design.md`'s diagram). RVW-113's three clauses were applied in the opposite direction to their words: the matrix was **not** re-run (its note still says "carried from sprint 5"), `REQ-104` c1–c3 were marked ✅ rather than unverified, and both strategy lines still claim the 20 × `MAX_FIELD` shape. Three of 18 findings are wrongly marked closed, all three by the same commit. | RVW-110, RVW-111, RVW-113; `app/main.py:146`; `design.md:54-90`; `test-strategy.md:29,58` | T1 | HIGH |
| **M5 — The traceability check reads structure, so a claim can be ✅ and unmeasured in one file without a finding.** `reqs.md:279` prints **REQ-104 c1–c2 ✅**; `:251` and `:270` print unmeasured. The audit parses `**Priority:**` and TST links; it reads neither the coverage table nor an evidence claim. It returned `AUD-001` (REQ-006) and nothing else — see `alignment.md`. | ran `project-audit.py --check traceability --json` (2026-12-11T10:37:23Z and again after seeding); `reqs.md:251,270,279,290` | T4 | HIGH |
| **M6 — A criterion nobody can reach was written as an acceptance test.** `REQ-104` c4 asked for "20 × `MAX_FIELD`" to be refused `400`; `httpx` will not build a 164 kB query string and the server's request-line limit rejects it first, so the shape never reaches the app. The test found it (`TCP-015:45-50`) and the requirement was amended — correct direction, but REQS has no step that asks "can a client send this?" | `TCP-015:33-50`; `reqs.md:248`; RVW-116 (ii) | T4 | MEDIUM |
| **M7 — The DA's own tally was wrong inside the finding about self-graded counts.** RVW-118 says "this sprint's 14" for a 19-finding sprint. 19 − the five `[AI-INTEGRITY]` findings = 14, which fits the arithmetic but is my reconstruction — the review does not say which section it counted — and it sets that 14 against sprint 5's all-in 28. The fix did not correct it. | RVW-118 (`review.md:238-245`) vs `review.md:23` | T5 | MEDIUM |
| **M8 — One quantity, five writers, four values.** Open findings: 0 (`status.yaml:67`) / 1 (`release.md:66`; RVW-114 has no `status:` line of its own, `review.md:187-194`). Fixed: 18 / 19 (`backlog.yaml:204`) / 25 (`+6`, `:279`). Budget: 3 of 3 (`plan-summary.md:16`) / 0 of 3 (`plan.yaml:30-33`). Sprint 5 recorded this as T5; it recurred with a larger spread. | `status.yaml:67`; `release.md:66`; `review.md:187-194`; `backlog.yaml:204,279`; `plan.yaml:30-33`; `plan-summary.md:16` | T5 | HIGH |
| **M9 — Deferral counters are the only governance mechanism that fired, and both were invented by hand.** `DEC-020` (REQ-006, third deferral → "deliver or retire in sprint 7") and `DEC-026` (container level, second deferral → "schedule or retire") each define a hard trigger in prose. Meanwhile the P16 counters read `consecutive_acceptances: 1`, `pushback_dismissed: 0`, `fix_attempts_on_current_symptom: 0` across a sprint in which the user overruled the agent's own risk assessment three times. | `status.yaml:69-71`; DEC-020; DEC-026; `plan-summary.md:50-51` | T5 | HIGH |
| **M10 — An opening activity skipped by substitution, third sprint.** `collect`/`assess` have not run since sprint 3; the plan states it ("Third sprint running with this substitution — recorded, not smoothed over") and nothing counts it. | `plan.yaml:89-97`; `plan-summary.md:29` | T6 | MEDIUM |
| **M11 — The user approved an artefact whose prose contradicts the requirement it previewed** (`preview.md:123-124` vs `REQ-007` c3), and the preview pass, the review's requirements-analyst and the DA all read the file without noticing. `ux-advocate` was not spawned at review — stated, not silent — but the defect is a *requirement* defect in preview clothing. | `preview.md:123-124`; `reqs.md:159`; `app/propose.py:96` | T4 | MEDIUM |
| **M12 — The delivery boundary did not exist, second sprint** (deviation d). P12's `--no-ff` merge and backup tag assume divergent histories; this project fast-forwards after every activity, so the merge creates nothing and the tag lands before the delivery commit. | `git rev-list --parents -n 1 6421c10`; `git rev-parse gse-backup/sprint-06-pre-main-merge` | T2 | MEDIUM |
| **M13 — The coach has been disabled for the project's whole life**, so eight monitoring axes produce nothing and COMPOUND is the only workflow observer. Recorded in sprint 5 as M13 and unchanged. | `config.yaml:60-61`; no `workflow_observations[]` in `status.yaml` | T6 | MEDIUM |
| **M14 — Calibration: the two P16 counters are still structurally inert, and the third signal (velocity) is a false pass.** 3 of 3 points "delivered" while the sprint also spent two fix rounds, one order swap and one failed deployment — none of which the budget counts. | `plan-summary.md:41-51`; `status.yaml:59,69-71` | T5 | HIGH |

### Themes (Consolidated)

| Theme | Effective practices | Friction points | Missing capabilities | Improvement proposal |
|---|---|---|---|---|
| **T1 — A gate that closes on the commit, not on the claim** (M3, M4) | Three half-remedies were caught here by re-reading the findings against the code and the strategy, and every *fully* applied remedy (RVW-101/103/105/111a) bought a test that can now fail | A finding is marked `fixed` when a commit message says so; nobody re-reads the remedy clause by clause, and the last canonical run of the sprint is not a recorded campaign at all. The same shape existed in sprint 5 (unreviewed fix passes, duplicate `count_recipes`) — third recurrence | no per-finding remedy checklist; no "close with a campaign" step in FIX; no rule that a release note may only quote a TCP | **MU-3** (FIX closes with a canonical run + TCP) and **MU-4** (remedy clauses recorded individually, `fixed` refused while any clause is open) |
| **T2 — Nothing binds the record to the build it describes** (M2, M12) | The DA's provenance pass worked exactly as designed: it re-derived which build each half of a table was measured on and found the "before" container postdated the fix (RVW-115). DEC-019's whole premise — the tag described a build nobody ran — was found by an advisor, not a tool | a deploy has no precondition on review; a delivery has no boundary to mark (fast-forward); the tag and the URL can describe different code and only a human notices | no `deployed_commit` precondition in DEPLOY; no delivery-boundary detection when `main == integration` | **MU-2** (deploy only a delivered tag, or record `deployed_while_unreviewed` in the TCP and the release) and the sprint-5 proposal on making the boundary explicit, re-proposed here because it recurred |
| **T3 — Two gates that cannot both be satisfied in the planned order** (M1) | The contradiction was detected within minutes and fixed by reordering, with the failed deployment id preserved (`aidhfkb0`) instead of hidden | ATDD's red commit and a build gate that runs the suite are incompatible while both are active; nothing at PLAN computes that. The reorder cost one failed deployment on a shared host | no ordering constraint derived from the sprint's activity set; no "red commit may not be on the deployed line" rule | **MU-1** (PLAN computes ordering constraints: any sprint containing a deploy schedules it after the last feature's green, or documents an exemption on the build gate) |
| **T4 — A requirement that describes the code, and a ✅ printed without a run** (M5, M6, M11) | REQ-104 c4's unreachability was found by a test and amended in the requirement — the right direction, recorded in RVW-116(ii) rather than smoothed | `REQ-007` c6's closed list was drafted against the implementation (RVW-117); `REQ-104` c1–c2 read ✅ from a 2 s regression guard; the approved preview states the ranking rule backwards. In all three the *requirement* was downstream of the code, and no check compares a closed enumeration, a target, or a ✅ to the run that would support it | no "closed list must come from the data" check; no claim-vs-evidence check; no criterion reachability check | **MU-5** (REQS: a closed enumeration must be sourced and negative-tested; a criterion no client can send is a finding) and **MU-6** (audit: one file that says ✅ and *unmeasured* is a finding) |
| **T5 — One quantity, many writers; and the only counter that works is written by a human** (M7, M8, M9, M14) | DEC-020 and DEC-026 are the strongest governance artefacts of the sprint: a deferral with a counter, a deadline and an excluded alternative ("retire to make the dashboard look finished" refused). And the DA found a wrong count in the review itself | four values for one quantity, in one sprint; the review's self-tally is arithmetically wrong inside the finding about wrong tallies; the P16 counters never move because the agent detects its own events; velocity reads 3/3 while 3/3 was also spent on repairs | no single writer for outcome metrics (sprint 5's proposal, unadopted); no arithmetic check on a DA tally; no first-class deferral ledger | **MU-7** (one metric writer, derived not typed), **MU-8** (tally recomputed from headings by the orchestrator), **MU-10** (deferral ledger as a mechanism, since two were invented by hand) |
| **T6 — The observer is off and the opening is skipped** (M10, M13) | COMPOUND's reading compensates for the missing coach, and it produced the fourteen observations above — including the ✅/unmeasured pair in one file, which no tool reported | eight axes, zero signal, three sprints; two opening activities, three sprints. Neither absence is visible in `/gse:status` | no visible "coach disabled" state; no budget on repeated skips | **MU-9** (skip budget: twice, then a DEC) plus sprint 5's T6 proposal (surface `coach: disabled`) |

### Calibration Falsifiability Review

_Two `plan-summary.md` archives carry `## Outcome Metrics` (sprints 5 and 6 — sprint 4's does not; the check
therefore runs on the minimum viable history and says so)._

| Constant | Value | Observed (sprint 5 / sprint 6) | Reading |
|---|---|---|---|
| Sprint complexity budget | 3 points (`config.yaml:37`) | **2 of 3 delivered / 3 of 3 delivered**; findings 28 / 19; findings per point **14 / 6.3** | Not contradicted as a ceiling, and 6.3 is a genuine improvement. But the budget measures *delivery* while the sprint's cost was delivery **plus** two fix rounds, an order swap and a failed deploy — all of which score 0 points. `complexity_budget` reads 0.0 ("3 of 3 spent"), which is a spend signal wearing a quality dimension's name |
| Findings density | — (no constant) | 14 / 6.3 per point; behaviour-half 23→10, evidence-half ~9→9 | The sprint's own thesis: the behaviour half is falling while the evidence half is flat. Two points is not a trend, but the *composition* is the metric worth tracking and it is available in both archives |
| P16 pushback threshold | beginner 3 / **intermediate 5** / expert 8 | `consecutive_acceptances` **1 / 1**; `pushback_dismissed` **0 / 0** | **Contradicted as a measurement.** DEC-020 records the user overruling the agent's risk assessment for the third consecutive sprint; the counter that should have counted it reads 0. A threshold nobody can reach because nothing increments the counter is not calibrated — it is inert |
| Root-cause escalation threshold | beginner 2 / **intermediate 3** / expert 4 | `fix_attempts_on_current_symptom` **0 / 0** across 10 fix passes (sprint 5) and 5 fix commits (sprint 6) | Same defect. The same *symptom class* — a claim weaker than its evidence — recurred at RVW-053 (sprint 3), RVW-080/093 (sprint 5) and RVW-116/117/119 (sprint 6) without ever escalating |
| Full mode's review trigger (DEC-006) | "after sprint 4 — if Full's ceremony consumed more than half the sprint for no finding a manual REVIEW would have missed" | 19 findings, 7 HIGH, 5 integrity — none of which the ordinary passes had caught; and three of the four pre-production passes each found something | The trigger did not fire; Full mode paid for itself again. Keep it |
| ATDD (`testing.strategy: auto`) | test-first for every code task tracing a REQ | worked as specified (six red tests, `4c806f2`) **and** produced a deployment failure the plan had not anticipated | The strategy is sound; the missing constant is an *ordering* rule relative to deploy gates (MU-1), not a change to ATDD |

**Conclusion:** no threshold needs a new number. Two counters need a deterministic trigger or should be retired,
the budget needs a companion effort signal, and the methodology needs three ordering/precondition rules it does
not have (deploy × red tests, deploy × review, fix × remedy). That last group is what the proposals below are.

### Methodology Update Proposals (concrete)

Ten proposals, each with the artefact that produced it and the observation that would show it working. Ordered
by expected value, not by cost. (These are proposals for the GSE-One update, written where the sprint's own
record can carry them; the closure Gate that would route them is reported as *not presented* below.)

| # | Proposal | Target | Evidence from this sprint | How we would know it worked |
|---|---|---|---|---|
| **MU-1** | **PLAN computes ordering constraints for the sprint's activity set.** If any selected task is a deploy/redeploy, the plan must state whether a red test can exist when it runs; default is "deploy last". | `/gse:plan` (Step: coherence) | `TCP-016:67-70`, `plan.yaml:116-140`: `aidhfkb0` failed on six red acceptance tests and Coolify rolled back | a sprint containing a deploy and an ATDD feature either orders the deploy last or carries a documented gate exemption — no failed deployment of this kind |
| **MU-2** | **DEPLOY precondition: deploy a delivered tag, or say you did not.** A deploy whose commit is not an ancestor of a delivery tag must write `deployed_while_unreviewed: <commit>` into its TCP, and DELIVER's release note must repeat it. | `/gse:deploy` + `/gse:deliver` | RVW-116; `TCP-016:23-28`; `release.md:111-113` | the public URL and the release tag name the same commit, or the record says in one field that they do not |
| **MU-3** | **FIX closes with a canonical run and a TCP.** After the last finding, FIX runs the project's canonical suite and records a campaign; a release note may not quote a test figure that no TCP holds. | `/gse:fix` (new step) + `/gse:deliver` (precondition) | M3: `release.md:64-65` quotes 49 / 90.76 %; the only pytest TCP is `TCP-015` (46, pre-fix) | every number in a release note resolves to a TCP id, and the TCP's commit is the delivered one |
| **MU-4** | **A finding's remedy is a checklist, not a paragraph.** `fixed_by_commit` may only be set when each remedy clause is marked applied; a re-check of the finding reads the clauses. | `/gse:fix` + `/gse:review` (re-check pass) | RVW-111 (page note missing), RVW-110 (diagram not updated), RVW-113 (matrix not re-run, ✅ written instead of *unverified*, strategy lines untouched) | no finding is `fixed` while a remedy clause is unimplemented — the three above would have stayed open, and one of them is the sprint's own evidence claim |
| **MU-5** | **REQS checks its own enumerations and reachability.** (a) A closed list in a criterion must be sourced from the data or the implementation and must carry one negative case. (b) A criterion no client can produce (an impossible request shape) is a finding, not a test expectation. | `/gse:reqs` (Step 7 quality checklist) | RVW-117 (`UNITS` vs c6); `REQ-104` c4 unreachable (`TCP-015:45-50`) | a closed list cannot drift from the code without a failing test; no acceptance criterion is refuted by the transport layer |
| **MU-6** | **`project-audit.py` gains a claim-vs-evidence check.** Deterministic: a REQ whose matrix row or trace bullet says verified while any row of the same file says unmeasured/unverified is a finding; likewise a matrix row and a trace bullet that disagree. | `.opencode/tools/project-audit.py --check traceability` (or a new `--check claims`) | `reqs.md:270` vs `:279`/`:290`; the same file, one sprint, no finding | running it on sprint 6's `reqs.md` yields a finding for REQ-104 — today it yields `AUD-001` only |
| **MU-7** | **One writer per outcome metric.** `status.yaml.review_findings_open` is derived from `review.md` at close; `plan.yaml.budget.consumed` is written by DELIVER; every artefact that quotes a metric cites the command. | state write contract (orchestrator "Sprint Plan Maintenance") | M8: 0/1 open, 18/19/25 fixed, 3/3 vs 0/3 consumed | the five numbers agree at close without anyone reconciling them by hand |
| **MU-8** | **A DA tally is recomputed, not typed.** The orchestrator counts findings from the `## SEVERITY` headings and per-finding `tags:` lines; a mismatch with the DA's prose is a finding. | `/gse:review` (P16 / DA contract) | M7: RVW-118's "14" against the review's own 19 | a review cannot publish a total that disagrees with its own sections (sprint 5's M11 was the same defect, one level up) |
| **MU-9** | **A skip budget for opening activities.** `collect`/`assess` may be substituted twice consecutively; the third is a plan-level decision that requires a DEC with a reason. | `/gse:plan` (skip reasons) | M10 / deviation g: three sprints, "recorded, not smoothed over", nothing counts it | the fourth sprint either ran them or carries a DEC saying why not |
| **MU-10** | **A deferral ledger is a mechanism, not a paragraph.** Per REQ/TASK: `deferrals: n`, `max: 2`; the third deferral is a Gate with two options — deliver, or retire with a DEC. | backlog/plan schema + `/gse:plan` | M9: DEC-020 and DEC-026 each had to invent the rule by hand, in prose, twice | the counter exists before the third deferral, and "we will get to it" cannot be written a fourth time |

**Not proposed, deliberately:** a fourth review perspective or a heavier fix ceremony. The evidence points the
other way — the four pre-production passes and the five review perspectives each paid for themselves; what
failed was the *closing* of findings and the *recording* of runs, both of which are cheap to enforce.

### Closure Gate Outcome

- **Observations collected:** 14 (M1–M14)
- **Themes identified:** 6 (T1–T6)
- **Route chosen:** **pending — the Gate was not presented.** This run was delegated to a fresh context whose
  write scope is fixed to five files (`compound.md`, the three `sprint-07/` seeds, `alignment.md`), so the
  three-option Gate (local export / tickets / both / Discuss) belongs to the orchestrator and the user.
  Recommendation if asked: **both, capped at 3** — **MU-2** (deploy × review), **MU-4** (remedy checklist) and
  **MU-6** (claim-vs-evidence audit) each carry a file-and-line example and each is mechanically enforceable;
  MU-1, MU-3 and MU-7 are the next three.
- **References:**
  - `methodology-feedback.md`: **not produced** — outside this run's write scope. It does not exist for sprint 6;
    the fourteen observations above are the only record of them.
  - `compound-tickets-draft.yaml`: **not produced** — no Gate, no tickets. Routing note carried from sprint 5:
    `config.yaml → github.upstream_repo` resolves to `https://github.com/fs-dlh/miniproject`, **this project's**
    tracker (where advisor tickets #3 and #4 are still open), not the GSE-One plugin repository; no plugin
    manifest was found. `gh` is available, so the dedup checks could run if the user picks option 2 or 3. Not run.
- **Workflow ledger:** 0 raw observations from 0 axes — `coach.enabled: false`; nothing to condense
  (§2.7 skipped). `status.yaml` was not written by this run (outside its write scope).

---

## Axe 3: Competency Capitalization

_Everything below is inferred from the record. Where the record is silent, it says so._

### Learning Notes Updated / Created

| LRN- | Topic | Source (sprint evidence) | Note file |
|---|---|---|---|
| — | — | none created | — |

**Why none:** `profile.yaml → dimensions.learning_goals: []` and `contextual_tips: false`, and no `docs/learning/`
note exists for sprint 6. Nothing was invented to fill the table.

### Competency Map Updates

`profile.yaml` carries **no competency map** (keys: `user`, `dimensions`, `inferred`, `evidence`, `provenance`).
There is nothing to update, so this table records observations a future map would be built from.

| Area | Before | After | Evidence |
|---|---|---|---|
| Deciding against the agent's own recommendation, and accepting the consequence | already demonstrated (DEC-010) | **strong**: chose the visible feature over the product's purpose for the third time *and* accepted a hard trigger that removes the option next sprint (DEC-020) | "the user chose it explicitly at sprint planning"; the excluded alternative ("retire now") is refused with a reason that is still true |
| Holding a level distinction under pressure | demonstrated (DEC-018) | **strong**: refused, for the second time, to count the deploy evidence as the container level (DEC-026) | DEC-026, excluded alternative 1 |
| Acting where the harness cannot | demonstrated (sprint 5) | **unchanged**: `docker pull` still fails on the local credential helper; the two actions the agent could not perform are named in `release.md:95` | `release.md:77,95`; DEC-026 |
| Asking for the counter-argument | profile evidence | **not observable this sprint** — no conversation is in the record; the artefacts hold the decisions, not the exchanges | — |
| Writing or reviewing the code | no evidence either way (sprint 5) | **no evidence either way**: all commits are authored by the single configured identity (`fs-dlh <faruk.sari@ai.dlh.lu>`), so the record cannot separate the user's commits from the agent's | `git log` author fields |

### Proactive LEARN Proposals

1. **Two gates that cannot both be satisfied: ATDD, build gates and deploy ordering.** This sprint's most
   expensive surprise, and the lesson generalises to any project whose CI runs the suite as its image gate.
   A 5-minute overview would name the constraint and the two ways out (order, or exemption).
2. **What makes a verifier able to fail.** The sprint is a catalogue: a fixture that cannot distinguish the sort
   keys, an assertion that passes on an empty render, a 2 s guard standing in for a 500 ms claim. The single
   test of a test — *would this fail if the property broke?* — is worth one session, with these three as the
   worked examples.
3. **A claim needs a unit, a population and an environment.** The difference between "it answers in 1.19 s in
   five runs, uninstrumented, on the test client" and "✅ under 0.5 s" is the whole of this sprint's integrity
   gap. P15's confidence tags are the language for it.

_These are proposals; the P14 preamble is offered at the next activity start, not here._

---

## Integration Outcomes

*Populated by `/gse:integrate` (Axe 2 routing) — runs after COMPOUND. Empty until integration runs.*

### Submitted Issues

| Source observation | Target | Issue URL |
|---|---|---|
| — | — | — |

### Deferred

| Source observation | Reason | Re-propose when |
|---|---|---|
| M1–M14 / T1–T6 (all six themes, ten proposals) | the closure Gate was not presented; this run's write scope excluded `methodology-feedback.md` and `compound-tickets-draft.yaml` | the user answers the Gate, or the same theme recurs next sprint |

---

## Summary

### Key Metrics

| Metric | Value |
|---|---|
| Items completed | 2 tasks delivered (TASK-015, 2 pts; TASK-018, 1 pt) + 18 of 19 findings fixed across 5 fix commits (`b62a6fe`, `277f502`, `0d2223d`, `66e43e4`, `f6fb0b2`) |
| Complexity consumed | 3 of 3 points (`plan-summary.md:16`, `status.yaml:59`); `plan.yaml:30-33` still reads 0 consumed — see M8 |
| Review findings resolved | **18 of 19** (7 HIGH + 11 MEDIUM fixed; `RVW-114` LOW open). The record also says 0 open (`status.yaml:67`) and 19 fixed (`backlog.yaml:204`) — both wrong |
| Learning notes generated | 0 (`learning_goals: []`, `contextual_tips: false`) |
| Health score delta | **8.1** at delivery (`status.yaml:51`) vs 8.6 at sprint 5's delivery — **−0.5**. `docs/health-history.yaml` has no row after sprint 3, so the series is discontinuous and the delta is the only comparable figure |

### Top 3 Takeaways

1. **The sprint's own thesis reproduced itself inside its own fix.** The review said each sprint adds "a layer of
   claims whose verifiers are one level weaker" (`review.md:41-43`); the fix for the finding that said so then
   printed **REQ-104 c1–c2 ✅** from a 2 s regression guard on a test client, in the same file whose matrix row
   says *unmeasured*, and left RVW-111's user-visible clause unimplemented. The mechanism is not the review; it is
   the closing of findings, and that is unreviewed by construction.
2. **Everything that was checked by a machine held; everything that was asserted by a sentence drifted.**
   `TCP-016`'s ordering invariant held; the correction it needed was found by re-deriving *which build* each
   half was measured on. The public URL, the release tag, the open-finding count and the budget were each a
   sentence, and each was wrong somewhere. The project's own best pattern — a claim is evidenced when the
   record contains something the false state cannot produce — is still the answer.
3. **Nothing about REQ-006 has improved, and this is now governed by a rule rather than a hope.** 0 of 3
   criteria, `Must`, no verifier, three sprints (`AUD-001`, unchanged); `REQ-101` c2b is the same claim and is
   equally unverified. DEC-020 makes sprint 7 a binary choice — deliver `TASK-004` or retire the requirement
   with a DEC — and the same rule now covers the unrun container level (DEC-026). If sprint 7 opens with a fourth
   deferral, the methodology has failed at the one thing this project keeps proving it needs: a counter that
   cannot be talked around.
