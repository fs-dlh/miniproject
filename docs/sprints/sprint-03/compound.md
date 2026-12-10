---
gse:
  type: compound
  sprint: 3
  status: draft
  created: "2026-12-10"
  updated: "2026-12-10T13:45:00Z"
  traces:
    derives_from: [PLN-002, TASK-005, TASK-007]
    implements: [REQ-002, REQ-102]
---

# Compound — Sprint 3

## Axe 1: Project Capitalization

### What Went Well

- **The new evidence found three real defects in the act of being written**: the 95×29 px header link, the
  tautological `TST-031`, and the policy test that would have broken every future `docker build`. None was
  visible from a green suite.
- **The delivery-integrity pass read `.dockerignore`.** Two sprints of review had not; a single agent with
  the brief "would this ship?" did, and stopped a build-breaking test from reaching `main`.
- **Requirements kept pace.** REQ-102 was added because a task had nothing to trace to, then corrected to
  87 % when the text and the code diverged — the requirement followed the implementation instead of
  describing a memory of it.

### What Could Be Improved

- **A test was written that could not run where the code runs.** `TST-027` read `.gse/config.yaml`; the
  image excludes `.gse/`. The host suite was green and the deployment was broken for the entire sprint.
- **Numbers were typed beside artefacts for the third sprint running** — 19-vs-25 (sprint 2), `1926e`
  (sprint 2), "21 findings / 16 MEDIUM" (this sprint, actually 20/15), `fixed_by_commit: HEAD`.
- **A destructive edit removed live content** — deleting a duplicated TST-027 block also deleted the
  TST-028…031 declarations, unnoticed until DELIVER's pre-flight.
- **Superseded evidence stayed cited** — `TCP-006` was still the delivery evidence after the harness was
  rewritten, and the strategy's topology numbers lagged the code by two rounds of edits.

### Patterns Discovered

- **A gate is a place, not a claim**: `--cov-fail-under` belongs where the whole suite runs, and a test
  asserting "the gate exists" must read only files that ship with the code.
- **Measure the rendered thing**: every layout claim asserted from the stylesheet was either false or
  unverifiable; every one measured in a browser was true within a day of being measured.
- **Evidence has a lifetime**: a campaign is authoritative only for the tree it ran on; superseding it is
  an edit to the backlog, not a new file.

### Best Practices Confirmed

- Resolve ids from the page instead of assuming them (`/recipes/{id}` rather than `/recipes/2`).
- A negative control turns a check that *can* pass into a check that *can fail* (the no-volume container).
- Ask the reviewer a question, not a premise — the ux pass corrected two of my own leading assumptions.

### Learning Notes Generated

- None written (`learning_goals: []`, `contextual_tips: false`). Two opt-in topics in Axe 3.

### Technical Debt

| Item | Why it matters | Where |
|---|---|---|
| 2 LOW findings open | `--no-cov` bypasses the floor; "20 tests" counts cases | release notes, sprint 3 |
| `/recipes/{id}/edit` outside the visual matrix | the last unmeasured screen | TASK-007 follow-up |
| `GET /new` invisible to pytest coverage | a user-facing page at 0 % in the report | TASK-005 follow-up |
| ARM64 build unproven | REQ-101 criterion 2 | TASK-008 |

## Axe 2: Methodology Capitalization

10 observations → 5 themes. **Route: local export only** (`methodology-feedback.md`); no tickets queued this
sprint, so `.gse/compound-tickets-draft.yaml` still holds sprint 2's three drafts for `/gse:integrate`.

### T1 — A test that cannot run where the code is deployed
`TST-027` read `.gse/config.yaml`; `.dockerignore` excludes `.gse/`. The image build failed from the moment
the test was added, while 27 tests passed on the host. **Proposal:** a packaging-sensitivity check — any test
reading a non-code path must assert that path is in the build context, or the build itself must run before
the sprint closes.

### T2 — Numbers and identifiers typed beside artefacts (recurring, third sprint)
`19/19` for a 25-test campaign, `fixed_by_commit: 1926e` (a placeholder hash), `campaign: TCP-002` (no such
file), "21 findings / 16 MEDIUM" (20/15), `fixed_by_commit: HEAD` (the review commit, containing no fix).
Each was caught by an independent reader; none by the activity that wrote it. **Proposal:** the counters
proposed in sprint 2 (generate evidence from the artefact; a state audit that resolves every campaign id and
commit hash) — still unshipped, and the failure has now recurred.

### T3 — Evidence superseded without repointing
A new campaign file was written but the backlog still cited the old one; strategy numbers lagged two edits;
a destructive block deletion removed live declarations. **Proposal:** "supersedes" as a field on the
campaign and a pre-DELIVER check that every `test_evidence.campaign` resolves to the newest campaign for
that task.

### T4 — Predicted skips were wrong again
`preview` was skipped with "the screens are unchanged"; one CSS rule changed geometry. In sprint 2 the same
class of prediction was wrong twice (REQS and DESIGN). **Proposal:** derive skips from the selected tasks'
*diff surface*, not from the sprint's description.

### T5 — Review briefs that lead the reviewer
My brief told the ux reviewer the language switcher was uncovered; it was covered (it lives in the base
layout), and the reviewer said so. A leading premise costs a reviewer's credibility budget and risks a false
"finding". **Proposal:** state premises as questions ("is X covered?") and require the reviewer to confirm
or refute them explicitly.

### Calibration check

Two `plan-summary.md` archives now carry `## Outcome Metrics` — the ≥ 2 threshold is met for the first time.
Across both sprints: velocity 3/3 points delivered twice, 2 fix rounds each, P16 counters at 0, devil's
advocate used at both deliveries. No constant is contradicted by this data; the pushback threshold has never
fired because the user does challenge outputs. Nothing to recalibrate yet — revisit at sprint 5.

**Workflow ledger:** coach disabled (`coach.enabled: false`), 0 raw observations, nothing condensed.

## Axe 3: Competency Capitalization

**Skills demonstrated:** choosing evidence over narrative (asking for the build result, not the table);
reading a review finding and asking for the root cause; holding the freeze rule when it was inconvenient
(REQ-101's correction went forward into sprint 3 rather than rewriting sprint 2).

**Gap observed:** the same one, three sprints running — **accepting a plausible number**. Every fabricated
figure in this project was mine, and every one was caught by someone else.

**Proposed learning topics (opt-in, no note written):**
1. *Deriving state instead of writing it* — why `git rev-parse HEAD` beats a typed hash, and what an audit
   that resolves references would look like.
2. *Where a gate belongs* — the difference between a check that runs and a check that is cited.

## Methodology routing

- Observations: 10 · Themes: 5 · Route: **local export only**
- Export: `docs/sprints/sprint-03/methodology-feedback.md`
- Tickets: none this sprint (sprint 2's drafts remain in `.gse/compound-tickets-draft.yaml`)
- Workflow ledger: 0 raw observations (coach disabled)
