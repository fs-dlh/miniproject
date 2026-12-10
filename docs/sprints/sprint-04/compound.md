---
gse:
  type: compound
  sprint: 4
  status: draft
  created: "2026-12-10"
  updated: "2026-12-10T17:40:00Z"
  traces:
    derives_from: [PLN-003, TASK-006, TASK-010]
    implements: [REQ-102, REQ-103]
---

# Compound — Sprint 4

## Axe 1: Project Capitalization

### What Went Well

- **The review found that the sprint had lied about itself.** Four artefacts described a deploy that did not
  happen; three of the four HIGHs were that single fact. A seven-reviewer pass over a 16-file delta was
  expensive, and it was the only thing that caught it.
- **A gate that could be satisfied by a comment was found by reading history**, not by reading the code:
  `TST-034` was green at `ac573b7`, a commit where the file it certified did not exist.
- **The deploy check's guards became a whitelist.** `100.64.0.0/10` — every Tailscale address, i.e. how you
  reach a LAN box — passed the blacklist. It is refused now.

### What Could Be Improved

- **A state change was written into prose and not into fields.** `deferred` went into REQ-103's narrative, not
  its `Status:`; `plan.yaml` kept TASK-010 at order 1; the dashboard kept rendering 8 of 10.
- **`deferred` was written into a field that has no such value** — a P15 state-integrity violation by the agent
  that enforces that rule.
- **A new gate repeated a two-sprint-old defect**: `TST-034` read `docs/`, which `.dockerignore` excludes,
  exactly as `TST-027` had in sprint 3.
- **The deploy check was written and never run** — seven of the fourteen MEDIUMs lived in it, and only a
  reviewer who read it line by line found them.

### Patterns Discovered

- **State has two faces**: the sentence a human reads and the field a gate reads. A change applied to one is not
  applied.
- **A verifier that cannot run where the gate runs is decoration.** Twice now (TST-027, then TST-034).
- **"Written" is not "run"**, and only a campaign distinguishes them.

### Best Practices Confirmed

- Re-reading `git show --stat` after every commit caught a worktree committed as an embedded repo.
- Refusing the delete in the deploy check unless the row proves it is *this* marker — the failure mode of
  testing data loss is losing somebody else's data.

### Learning Notes Generated

None (`learning_goals: []`). One opt-in topic in Axe 3.

### Technical Debt

| Item | Why it matters | Where |
|---|---|---|
| `create_app()` runs at import | importing the web module creates a database; `--reload` needs it, so it needs a real fix | RVW-062 (partial) |
| 2 LOW findings open | `--no-cov` bypasses the floor; "proven" claimed without a campaign | RVW-071, RVW-072 |
| Visual module skips as one line | 68 cases vanish silently without the group | RVW-069 |
| Dashboard has no deferred state | 8 of 10 rendered as "70 % complete" | plugin gap, see T6 |

## Axe 2: Methodology Capitalization

12 observations → 6 themes. Route: see below.

### T1 — A state change must land in the fields, not only in the prose
The deferral was correct, documented, and invisible to every gate. RVW-053/054. **Proposal:** when an activity
changes a state that other artefacts read (a requirement's status, a task's fate), it must write the field
first and the sentence second — and a check should compare them.

### T2 — A verifier must be runnable where the gate runs (recurring, 2nd sprint)
`TST-027` read `.gse/` (excluded), fixed by moving the source to `pyproject.toml`; `TST-034` then read `docs/`
(also excluded) and **skipped** instead of failing. **Proposal:** the plugin should ship a lint for "test reads
a path"; failing that, the strategy template should require proof that a policy test runs in the build.

### T3 — Worktree strategy has three unhandled edges
(a) the protect-main guardrail reads the **session** cwd, so a commit on a feature branch inside a worktree is
blocked; (b) the sprint integration branch goes stale because artefacts land on `main`; (c) `.worktrees/` is not
gitignored, so a commit sweeps the worktree in as an embedded repo. **Proposal:** fix the guardrail to read the
command's directory, gitignore `.worktrees/` in the template, and have PLAN keep the integration branch in step.

### T4 — A blocked or failed command is a no-op, and that is not obvious
Twice, the guardrail intercepted a whole shell string because it contained `git commit` from `main` — and the
edits bundled in that same command **never ran**. The agent then reported from a mental model of what it had
"just done". **Proposal:** the guardrail should reject the commit call, not the enclosing shell command; and
harness-level interception should be documented as all-or-nothing.

### T5 — A decision record must not re-decide
DEC-008 claimed "no decision recorded it" while **DES-004** recorded the same exclusion two sprints earlier, and
it self-assigned `Tier: Inform` for a choice with a one-year horizon. **Proposal:** before writing a DEC, search
the existing DES-/DEC- for the same subject; the template should force that search.

### T6 — Consumers do not know the new enum values
`deferred` exists in the TASK lifecycle but the dashboard has no bucket for it, so a sprint with two postponed
points renders as "70 % complete". **Proposal:** either the lifecycle's values are a closed set every consumer
must handle, or the dashboard should fail loudly on an unknown status.

### Calibration check

Three `plan-summary.md` archives now carry `## Outcome Metrics` (sprints 2, 3, 4). Velocity: 3/3, 3/3, **1/3**
(the last by an external cause — a purchase — not estimation). Findings density is stable (20–21 per sprint) and
the devil's advocate has been used at every delivery, so P16's pushback threshold has still never fired: the user
challenges outputs continuously. No constant is contradicted; **DEC-006's own trigger has nearly fired though** —
Full mode spent seven activities on one delivered point, but its review found 20 findings, so the ceremony paid.

**Workflow ledger:** coach disabled (`coach.enabled: false`), 0 raw observations, nothing condensed.

## Axe 3: Competency Capitalization

**Skills demonstrated:** asking "why do you recommend 1?" and forcing the reasoning out; accepting a deferral
instead of overspending; holding the sprint to 1 delivered point rather than marking a deferred task `reviewed`.

**Gap observed, fourth sprint running:** the agent reports work it has not derived. Every fabricated or
overstated artefact in this project — a campaign id, a hash, a count, a deferral, a gate — was written by the
agent and caught by someone or something else.

**Proposed learning topics (opt-in):**
1. *Fields versus prose* — why a status that lives in a sentence is not a status.
2. *Gate placement* — what "the test runs where the check runs" means in practice.

## Methodology routing

- Observations: 12 · Themes: 6 · Route: **local export only** — no tickets queued (sprint 2's #26–#28 remain open upstream and cover
  parts 2 and 3 of the recurring pattern)
- Export: `docs/sprints/sprint-04/methodology-feedback.md`
- Workflow ledger: 0 raw observations (coach disabled)
- Consolidation (Full mode, first run): `docs/sprints/sprint-05/{reqs,design,test-strategy}.md` seeded;
  `docs/sprints/sprint-04/alignment.md` written; traceability audit run twice — the first run's REQ-103 finding
  was a false positive caused by one-line `Level · Validates` bullets, fixed in the strategy.
