---
gse:
  type: compound
  sprint: 2
  status: draft
  created: "2026-12-10"
  updated: "2026-12-10T11:30:00Z"
  traces:
    derives_from: [PLN-001, TASK-002, TASK-003]
    implements: [REQ-003, REQ-005, REQ-101]
---

# Compound — Sprint 2

## Axe 1: Project Capitalization

### What Went Well

- **The review paid for itself three times.** Seven independent reviewers found three defects that would
  have shipped: the `İ` search bug (REQ-002, a Must), `python -m seed` writing into the home database, and
  a fabricated test-evidence entry. None were visible from a green test suite.
- **Requirements were restated before building.** Making REQ-003's redeploy claim checkable ("stop/start on
  the same `/data`", "new container, same `/data`") turned a paragraph into something a script could pass
  or fail — and it did fail, in the negative control, the first time.
- **Evidence became executable.** `tests/e2e/container_check.sh` replaced a transcript with a repeatable
  check that exits non-zero, and its negative control proves the mount is what preserves data.
- **Small, honest increments.** 16 → 25 tests, 3 points of scope, everything traced to a REQ.

### What Could Be Improved

- **Three artefacts were written before the facts existed** (a campaign id with no file, a commit hash that
  does not exist, a container output pasted from an older script). All three were caught by the
  devil's-advocate passes — which is the system working, but the writing should not have happened.
- **Doc/code contradictions lingered** (the diagram placing the seed inside the server; DES-003 describing a
  `COUNT(*)` the code never used). Reviewers found them; a reader would have believed them.
- **Format drift between writers and readers** (test-strategy tables vs `### TST-NNN`) made the dashboard
  report 0/6 REQs tested while 6/6 were.
- **State files were committed on feature branches**, so `plan.yaml` diverged between them and had to be
  reconciled by hand at delivery.

### Patterns Discovered

- **Guard-and-seed** (`seed.py`): refuse a non-empty table, refuse an unset `DATA_DIR` — a one-shot data
  command is safe when it can say no twice.
- **Evidence script with a negative control**: any check that "cannot fail" is not a check. Both the e2e
  restart leg and the health poll were rewritten after proving they passed on a broken setup.
- **Derived index column** (`search_text`): fold once at write, match at read, and re-index on startup so
  old rows heal.

### Best Practices Confirmed

- One test per Given/When/Then scenario, each carrying its TST and REQ id.
- Every commit carries `Sprint:` / `Task:` / `Traces:` trailers — it made scope reconciliation mechanical.
- Transcribe claims from captured output; never retype them.

### Learning Notes Generated

- None written this sprint (profile: `learning_goals: []`, `contextual_tips: false`). Two optional topics are
  proposed in Axe 3 instead of being imposed.

### Technical Debt

| Item | Why it matters | Backlog |
|---|---|---|
| 5 LOW review findings open | RVW-017…021 | TASK-005 + a `refactor` item to be created |
| No coverage figure | `pytest-cov` absent | TASK-005 (pool) |
| Visual claims manual | no browser test | TASK-006 candidate |
| ARM64 build unproven | REQ-101 open half | TASK-007 candidate |

## Axe 2: Methodology Capitalization

12 observations, grouped into 5 themes. Route: **both** — local export + ticket proposals.

### T1 — State files accept plausible values that are not in the schema
**Observations:**
- `git.strategy: branch` (valid: `worktree | branch-only | none`) — caught only when PRODUCE read it.
- `dependency_audit` at the config root instead of `testing.dependency_audit` — Step 2.5 would have skipped silently.
- `sessions_without_progress` nested under `counters` instead of top level.
- A health block with 8 dimensions on a 0–100 scale in Lightweight mode, which computes 3 on 0–10.
**Effective:** the activities that read these values reported the mismatch when probed.
**Friction:** nothing validates a state file at write time; a wrong enum is invisible until a later activity
silently degrades.
**Proposal:** a `schema` check in `project-audit.py --check state` (enums, required paths, scale) run at
every activity start, and a warning in the template's comment lines.

### T2 — Evidence artefacts written before the run
**Observations:**
- `test_evidence` with `campaign: TCP-002` and an impossible `run_at` (RVW-001).
- The same block corrected to `TCP-003` but still carrying `19/19` against a 25-test campaign (RVW-023).
- `fixed_by_commit: 1926e` on twelve findings — a hash that does not exist (RVW-024).
- TCP-001 pasting output from the pre-fix script (RVW-022).
**Effective:** all four were caught, three by an independent devil's advocate.
**Friction:** every one was written by the agent while reporting "fixed" — the state looked better than it was.
**Proposal:** generate `test_evidence` and `fixed_by_commit` from the run/commit that produced them (a
helper that reads the last campaign file and the current HEAD), never by hand; add a `state-audit` check
that every `campaign:` resolves to a file in `test-reports/` and every `fixed_by_commit` resolves via
`git rev-parse`.

### T3 — Writers and readers disagree on artefact shape
**Observations:**
- `test-strategy.md` written as a table; `dashboard.py` and DELIVER's level guardrail parse `### TST-NNN` +
  `- **Validates:**`, so the dashboard showed **0/6 REQs tested** for a project at 6/6.
- Sprint-1's strategy (adopted) had the same shape, so even fixing sprint 2 alone would have left the count wrong.
**Effective:** reading `parse_tst_links` settled it in one minute.
**Friction:** the template says "authoritative format" but the agent produced a readable variant; the failure
is silent (a wrong number, not an error).
**Proposal:** templates for `test-strategy.md` ship a filled `### TST-000` example, and `project-audit.py`
warns when a strategy declares TSTs that the parser cannot see.

### T4 — Activity sequence friction in Lightweight
**Observations:**
- PLAN skipped `reqs`; the user invoked `/gse:reqs` anyway and it found real work (REQ-005, a checkable REQ-003).
- DESIGN is not in the Lightweight sequence; it was run explicitly and produced DEC-004, which shaped TASK-002.
- PREVIEW gated at the first TASK of a sprint with no UI change.
**Effective:** every skip was reversible and recorded in `workflow.skipped` with a reason.
**Friction:** the sequence assumptions ("no new requirement", "no design needed") were wrong twice in one
sprint; the user had to override the plan to correct them.
**Proposal:** at PLAN time, derive skips from the *tasks* rather than the mode defaults — a config task that
touches deployment usually needs a decision record; and make PREVIEW's gate describe what changed since the
last preview instead of asking once per sprint.

### T5 — Branch-only has no rule for state files
**Observations:**
- PRODUCE commits `.gse/*` on the feature branch; the second TASK's branch then starts from an older
  `plan.yaml` (0/3 consumed) and the values diverge.
- At DELIVER, both feature branches had to be merged and state reconciled by hand.
**Effective:** merging feature → integration before finishing kept it linear.
**Friction:** the methodology does not say where state lives under `branch-only`; every sprint pays for it.
**Proposal:** state files are committed on the integration branch only, and PRODUCE stages code/test/doc
changes on the feature branch — one sentence in the PRODUCE skill.

### Calibration check

Only one `plan-summary.md` carries `## Outcome Metrics` (this sprint), so the ≥ 2-archive threshold is not
met — the falsifiability review is skipped rather than run on a single point.

## Axe 3: Competency Capitalization

The user worked across requirements articulation, review triage, and delivery discipline in one session.

**Skills demonstrated:**
- Choosing a stack from stated trade-offs and asking for the counter-argument.
- Catching a UI defect from a screenshot and rejecting a "fix" that only moved the problem.
- Reading a finding and asking for the root cause rather than the patch.

**Gaps observed:** none blocking. The one recurring theme is **accepting a plausible number** (a green test
count, a health score) without checking what produced it — which is exactly what the review found the agent
doing.

**Proposed learning topics (opt-in, no note written):**
1. *Reading evidence critically* — how to spot a state file that reports success without a run behind it.
2. *Test shapes that machines can read* — why `### TST-NNN` beats a tidy table.

## Methodology routing

- Observations: 12 · Themes: 5 · Route: **both**
- Local export: `docs/sprints/sprint-02/methodology-feedback.md`
- Ticket drafts: `.gse/compound-tickets-draft.yaml` (queued for `/gse:integrate` Axe 2, max 3)
- Workflow ledger: coach disabled this sprint (`coach.enabled: false`), so 0 raw observations were condensed.
