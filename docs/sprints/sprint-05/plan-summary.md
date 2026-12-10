---
gse:
  id: PLN-004
  type: plan-summary
  sprint: 5
  status: done
  created: "2026-12-10"
  updated: "2026-12-10"
  traces:
    derives_from: [TASK-010]
---

# Sprint 5 — Plan Summary

**Goal:** Put the app online. Provision the host, run the first ARM64 deploy, and execute TST-033's two phases
against the real URL — the only way REQ-103 and REQ-101 criterion 2 stop being deferred.
**Mode:** full | **Budget:** 3 pts (2 consumed, 1 remaining)
**Period:** 2026-12-10T13:54:14Z → 2026-12-10T15:28:32Z

## Tasks

| TASK | Description | Complexity | Final Status |
|------|-------------|-----------|--------------|
| TASK-010 | First deploy on the course server (ARM64), and record the CI exclusion of browser tests | 2 | **delivered** (v0.1.3) |

_TASK-004 (home instance) and TASK-011 (container level, created at delivery) are pool items, not sprint items._

## Activity Flow

| # | Activity | Completed | Notes |
|---|----------|-----------|-------|
| 1 | plan | 13:54:14Z | PLN-004 opened; TASK-010 carried at 2 of 3 points |
| 2 | reqs | 13:58:39Z | 9 REQs approved; REQ-101 c2 and REQ-103 re-scheduled; DEC-010 |
| 3 | design | 14:00:51Z | DES-009/DES-010 + DEC-011: deploy evidence needs before/after identifiers |
| 4 | produce | 14:22:57Z | TST-033 phases 1–2 PASS; the learner id was then corrected (DEC-013) and the cycle re-run |
| 5 | review | 14:38:30Z | 28 findings (1 CRITICAL, 5 HIGH, 18 MEDIUM, 4 LOW) |
| 6 | fix | 15:28:32Z | 24 blocking findings fixed in 9 passes + 1 inline close; TASK-010 done |

**Skipped:** `collect` and `assess` (opening sequence replaced by a health run and the sprint-4 alignment
report — a deviation recorded at plan time, third sprint running); `preview` (no user-visible change: `git diff
app/` empty at plan time — although six app files changed later, during the fixes); `tests` (strategy carried
unchanged and already declared the deploy level; the verifier ran inside PRODUCE).

## Scope Changes

| Timestamp | Trigger | Description | Budget |
|---|---|---|---|
| 13:54:14Z | plan | TASK-010 carried from sprint 4; TASK-001/008/009 archived as closed-as-moot | +2 pts |
| 14:22:57Z | produce | Two deployment-layer settings added under DEC-012 (persistent `/data`, post-deploy seed+probe) | 0 |
| 14:38:30Z | review | 24 HIGH+CRITICAL+MEDIUM findings → fix inserted before deliver | 0 |
| 14:56:27Z | user-request | `DEPLOY_USER` corrected (`learner01` → `v01`): instance redeployed, TCP-012 supersedes TCP-011, old app removed | 0 |

## Coherence

- `velocity_risk` was raised **at plan time** and vindicated: the sprint delivered 2 of 3 planned points.
- A second, unplanned pressure appeared: **28 review findings against a 2-point task**. The fix passes consumed
  the remaining point's worth of session time without consuming budget, which is why `complexity_budget` reads
  3.3 at delivery — the metric measures points, not effort.
- No `budget_pressure` alert fired; no `significant_scope_drift` (the task never changed).

## Outcome Metrics (calibration data)

| Metric | Value | Formula / source |
|--------|-------|------------------|
| velocity_points | **2 of 3** | `plan.yaml.budget` (2 consumed, 1 remaining) |
| findings_per_point | **14** | 28 findings ÷ 2 points consumed — a 2-point task producing 28 findings is the sprint's real signal |
| review_rounds | **1** | `plan.yaml.workflow.completed` |
| fix_rounds | **10** | 9 `/gse:fix` invocations + 1 inline close, from `status.activity_history` — `plan.yaml.workflow.completed` records fix once, at close, and undercounts |
| pushback_dismissed_at_close | **0** | `status.yaml` |
| consecutive_acceptances_at_close | **1** | `status.yaml` (the counter had been structurally inert — RVW-096 — and was repaired this sprint) |
| da_escalations | **0** | no threshold reached in a fix pass; one devil's-advocate pass ran at review |

**Calibration note for `/gse:compound`:** the plan estimated "a first deploy is an unknown, not an estimate" and
budgeted 2 points. The deploy itself took one session; the *evidence* took four more. The estimate was right
about the deploy and wrong about the deliverable — for infrastructure work, the artefact is the evidence, not
the running service.
