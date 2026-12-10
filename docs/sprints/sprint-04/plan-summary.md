---
gse:
  id: PLN-003
  type: plan-summary
  sprint: 4
  status: completed
  created: "2026-12-10"
  updated: "2026-12-10T17:15:00Z"
  read_only: true
  traces:
    derives_from: [REQ-102, REQ-103]
    implements: [TASK-006, TASK-010]
---

# Sprint 4 — plan snapshot (read-only)

## Goal

> Close the five LOW review findings and put the deploy check in place. The first deploy itself was postponed
> (TASK-010 deferred — needs a paid host), so REQ-101 c2 and REQ-103 stay deferred to sprint 5.

## Mode and budget

| | |
|---|---|
| Mode | **full** (first sprint in Full, DEC-006) |
| Budget | 3 points |
| Delivered | 1 point (TASK-006) |
| Deferred | 2 points (TASK-010) |
| Consumed | 1 |

## Tasks

| Task | Type | Points | Outcome |
|---|---|---|---|
| TASK-006 | code | 1 | **delivered** — five LOW findings closed, `app/validation.py`, TST-034/035/036/037 |
| TASK-010 | config | 2 | **deferred** — TST-033 written and its refusals proven; the deploy needs a paid host (DEC-009) |

## Activity flow

`plan` → `reqs` → `design` → `preview (skipped)` → `tests` → `produce` ×2 (second partial) → `review` → `fix` ×2 → `deliver`.
`collect` and `assess` were skipped at the opening: PLAN was invoked directly (recorded in `workflow.skipped`).

## Scope changes

| When | Trigger | Change |
|---|---|---|
| 14:20Z | plan | TASK-008 folded into TASK-010; TASK-001 and TASK-009 closed as moot |
| 16:10Z | user | TASK-010 deferred — the deploy needs a paid Hetzner instance |
| 16:30Z | review | 20 findings → `fix` inserted before `deliver` |

## Coherence

- **Budget pressure**: 2 of 3 points returned unspent by the deferral.
- **Velocity**: 1 point delivered of 3 planned — the first sprint below plan, and the cause is external (a purchase), not estimation.
- **Full mode's cost is now visible**: seven activities ran for one delivered point. DEC-006's review trigger ("if ceremony consumed more than half the sprint for no finding a manual review would have missed") is close to firing — the seven-reviewer pass found 20 findings, so it did earn its cost this time.

## Risks

| Risk | Outcome |
|---|---|
| Full ceremony around a 3-point sprint | Confirmed: 7 activities, 1 point delivered |
| Deploy half-works | Not tested — no deploy |
| Deferral gets lost | **It did**, in four artefacts out of five (RVW-053) — and was fixed |

## Outcome metrics

| Metric | Value |
|---|---|
| Velocity | 1 / 3 points delivered (deferral, not slippage) |
| Review findings density | 20 findings over 16 files (+396/−61) |
| Review/fix rounds | 1 review, 2 fix passes |
| Findings fixed before delivery | 18 of 20 (all HIGH and MEDIUM) |
| Defects the new evidence found | 4 HIGH — of which 3 were the deferral being misreported |
| Test growth | 27 → 31 pytest; +2 policy tests; +1 deploy script |
| P16 counters at close | `fix_attempts_on_current_symptom: 0`, `consecutive_acceptances: 0` |
