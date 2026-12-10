---
gse:
  id: PLN-002
  type: plan-summary
  sprint: 3
  status: completed
  created: "2026-12-10"
  updated: "2026-12-10T13:30:00Z"
  read_only: true
  traces:
    derives_from: [REQ-002, REQ-102]
    implements: [TASK-005, TASK-007]
---

# Sprint 3 — plan snapshot (read-only)

## Goal

> Close the two evidence gaps the card still carries — a measured coverage number, and automated checks for
> the visual claims that today rest on manual screenshots — so nothing in the demo is believed only because
> a human looked at it once.

## Mode and budget

| | |
|---|---|
| Mode | Lightweight |
| Budget | 3 points |
| Consumed | 3 |
| Remaining | 0 |

## Tasks delivered

| Task | Type | Points | Outcome |
|---|---|---|---|
| TASK-005 | test | 1 | coverage measured (90.39 %), floor 87 % enforced by the image build, TST-027 self-verifying |
| TASK-007 | test | 2 | 68 browser cases across 5 routes × 3 languages × 3 viewports; found the 95×29 px brand link |

## Activity flow

`plan` → `reqs` → `produce` ×2 → `review` → `fix` ×2 → `deliver`. `preview` skipped (no new screen; reason
amended after RVW-048 because one CSS rule did change geometry).

## Scope changes

| When | Trigger | Change |
|---|---|---|
| 11:50Z | user | Home install (TASK-004) deferred to 18:00 — user at the course, not at the home machine |
| 11:58Z | user | REQ-102 added: TASK-005 had no requirement to trace to, and the project had no coverage target |
| 12:40Z | review | 20 findings → `fix` inserted before `deliver` |

## Coherence

- Budget 3/3 consumed, delivered.
- One requirement added mid-sprint (REQ-102) — recorded, traced, and used.
- No alerts.

## Risks

| Risk | Outcome |
|---|---|
| Playwright bloats the image | Did not happen — separate group, `uv sync --frozen` would uninstall it; TST-032 now asserts it |
| REQ-101/REQ-102 froze with stale text | REQ-101 restated in sprint 3; REQ-102 corrected after the delivery-integrity pass |
| A coverage number flatters | Mitigated by naming uncovered areas beside the number in every TCP |

## Outcome metrics

| Metric | Value |
|---|---|
| Velocity | 2 tasks / 3 points in one session |
| Review findings density | 20 findings over 13 files (+670/−53) |
| Review/fix rounds | 1 review, 2 fix passes, 1 delivery-integrity pass |
| Findings fixed before delivery | 18 of 20 (all HIGH and MEDIUM) |
| Defects found by the new evidence | **3** — 95×29 px brand link, TST-031 tautology, build-breaking policy test |
| Test growth | 25 → 27 pytest; 20 → 68 visual cases |
| P16 counters at close | `fix_attempts_on_current_symptom: 0`, `consecutive_acceptances: 0` |
