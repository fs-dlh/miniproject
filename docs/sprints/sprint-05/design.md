---
gse:
  type: design
  sprint: 5
  branch: gse/sprint-05/integration
  status: seeded
  carried_from: 4
  created: "2026-12-10"
  updated: "2026-12-10T17:30:00Z"
  traces:
    derives_from: [PLN-003]
---

# Design — Sprint 5 (seeded)

## Carried overview

The authoritative system overview is spread across the sprint that last changed each part:

| Part | Authority |
|---|---|
| Architecture, component diagram, routes, data model, shared state, technology choices | `docs/sprints/sprint-02/design.md` (carried again by sprint 3) |
| Test topology (four levels: integration, container, visual, deploy) | `docs/sprints/sprint-03/design.md`, updated by sprint 4 |
| `app/validation.py` layer and the deploy check contract | `docs/sprints/sprint-04/design.md` (DES-006, DES-007, DES-008) |

Sprint 5 should merge these into one carried overview when it runs DESIGN — the split is recorded here rather
than pretended away.

## Decisions in force

DES-001 layered single process · DES-002 derived `search_text` · DES-003 manual seed, non-empty table refused ·
DES-004 browser suite out of the image · DES-005 one coverage floor, enforced by the deployment · DES-006
two-phase deploy check with host guards · DES-007 the TST policy test reads the shipped manifest · DES-008
validation is its own module.

Related: DEC-007 (deploy check is two-phase), DEC-008 (browser suite manually gated), DEC-009 (sprint 4
delivered with REQ-103 deferred).
