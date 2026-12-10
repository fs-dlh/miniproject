---
gse:
  type: review
  sprint: 1
  branch: main
  status: reviewed
  created: "2026-12-10"
  updated: "2026-12-10"
  traces:
    derives_from: [REQ-001, REQ-002, REQ-003, REQ-004]
  provenance:
    source: "/gse:assess run on 2026-12-10 (no --report flag; recorded afterwards so GAP ids are resolvable)"
---

# Gap analysis — recorded 2026-12-10

Goals are the four requirements in `reqs.md` plus the deployment, demo and home-instance
commitments of `docs/project.md`. Full narrative: the `/gse:assess` session.

| Goal | Status | Covered by | Missing |
|---|---|---|---|
| G1 Save a recipe | covered | REQ-001, TST-001…006 | — |
| G2 Find and read it | covered | REQ-002, TST-007…010 | automated visual check |
| G3 Same box from any device | partial | REQ-003, TST-011, TST-012 | redeploy survival unproven |
| G4 Interface languages | covered | REQ-004, TST-013…016 | — |
| G5 Course deployment contract | partial | Dockerfile, `tutor stack py --check` | image never built; memory unmeasured |
| G6 Demo with sample data | uncovered | — | no seed data or seed script |
| G7 Home instance | uncovered | — | never installed; no service unit |

## Gaps

| ID | Gap | Task |
|---|---|---|
| GAP-01 | No REQ/DES/TST traceability, no GSE state | — (closed by this adoption, except DESIGN: no `DES-` exists) |
| GAP-02 | Redeploy persistence unproven (REQ-003 criterion open) | TASK-003 |
| GAP-03 | No seed data or seed script for the demo | TASK-002 |
| GAP-04 | Home instance not installed, no systemd unit | TASK-004 |
| GAP-05 | Image never built; RSS vs the 512 MB ceiling unmeasured | TASK-003 |
| GAP-06 | No coverage figure and no automated visual evidence | TASK-005 |

## Standing risk

The public demo is writable and unauthenticated. The card accepts this and limits the exposure to
sample data — but the sample data does not exist yet (GAP-03), so the demo URL would open empty and
could be wiped by any visitor.
