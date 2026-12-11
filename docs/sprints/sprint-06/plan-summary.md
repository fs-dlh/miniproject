---
gse:
  id: PLN-005
  type: plan-summary
  sprint: 6
  status: done
  created: "2026-12-11"
  updated: "2026-12-11T10:35:47Z"
  traces:
    derives_from: [TASK-015, TASK-018]
---

# Sprint 6 — Plan Summary

**Goal:** Make the demo match the release, and let a cook propose a meal from what is already in the cupboard. Redeploy main so the public instance stops contradicting v0.1.3, then ship "propose recipes from selected ingredients" — the one new end-user request that needs no new data and no cloud.
**Mode:** full | **Budget:** 3 pts (3 consumed, 0 remaining)

## Tasks

| TASK | Description | Complexity | Final Status |
|---|---|---|---|
| TASK-018 | Redeploy main so the public instance matches the release | 1 | **delivered** |
| TASK-015 | Propose recipes for selected ingredients | 2 | **delivered** |

## Activity Flow

plan → reqs → design → preview → tests → produce (order swapped mid-sprint) → review → fix → deliver.

**Skipped:** `collect` and `assess` for the third sprint (the alignment report and the end-user intake stood in).

## Scope Changes

- Order swapped: `TASK-015` before `TASK-018`, after the red acceptance tests blocked the deploy build.
- `TASK-014` resized 2 → 3 (normalised matching, `DEC-021`); `TASK-017` 3 → 2 (same-language first, `DEC-022`);
  `TASK-019` created for the ingredient vocabulary.

## Coherence

`velocity_risk` raised at plan; the sprint took one extra pass (order swap) it had not planned.

## Outcome Metrics (calibration data)

| Metric | Value | Source |
|---|---|---|
| velocity_points | 3 of 3 | plan budget |
| findings_per_point | 6.3 | 19 findings ÷ 3 points |
| review_rounds | 1 | workflow |
| fix_rounds | 2 (HIGH, MEDIUM) | workflow |
| pushback_dismissed_at_close | 0 | status |
| consecutive_acceptances_at_close | 1 | status |
| da_escalations | 0 (one DA pass at review) | review |

**Calibration:** last sprint a 2-point task produced 28 findings; this one produced 19 for 3 points, and the
share about *behaviour* fell from 23 to 10. The evidence layer, however, held at ~9 per sprint.
