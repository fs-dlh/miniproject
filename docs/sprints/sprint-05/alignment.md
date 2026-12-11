---
gse:
  type: alignment
  sprint: 5
  branch: gse/sprint-05/integration
  traces:
    derives_from: [PLN-004]
    decided_by: []
  status: draft
  created: "2026-12-11"
  updated: "2026-12-11T08:50:08Z"
---

# Alignment — Sprint 5

> Written by `/gse:compound` Step 4.5 — Sprint Consolidation (Full mode), after the next sprint's starting
> files were seeded in `docs/sprints/sprint-06/`. It checks that requirements and tests still agree across the
> whole project (all sprints, archive included). Read by the next `/gse:plan` Step 0.7 as an Inform display.

## Summary

| Measure | Count |
|---|---|
| REQs active (end of sprint) | 9 (REQ-001…006, REQ-101…103) |
| REQs added this sprint | 0 |
| REQs changed this sprint | 2 — REQ-103 (verified 2026-12-10, TCP-012/TCP-013) and REQ-101 (criterion 2 split into c2a / c2b, DEC-015) |
| REQs retired this sprint | 0 |
| TSTs added this sprint | 3 — TST-038, TST-039, TST-040 |

_Feature slugs inferred during carry-over (REQs that had none):_ **none** — all nine ids carry a `**Feature:**`
bullet (`recipe-crud`, `find-and-read`, `shared-store`, `ui-languages`, `demo-data`, `home-instance`,
`deployment-limits`, `test-evidence`, `public-instance`).

_One field was repaired, not a requirement changed:_ **REQ-006's `**Priority:** Must` bullet was absent from
`sprint-05/reqs.md`** and is restored in `sprint-06/reqs.md`. The value is not inferred — `sprint-04/reqs.md:121`,
`DEC-010` and sprint 5's own matrix and coverage table all state `Must`. The absence had a consequence, recorded
under *Requirements ↔ Tests* below.

## Requirements ↔ Tests

_Findings of the `traceability` check (`project-audit.py --check traceability`), run twice in this activity — before and after the seeded `sprint-06/reqs.md` replaced `sprint-05/reqs.md` as the "latest" requirements file._

| Severity | Finding | IDs |
|---|---|---|
| MEDIUM | `AUD-001` **Must REQ without TST: REQ-006** — priority Must, status approved, not validated by any TST in `docs/sprints/` or `docs/archive/` (spec §P6 — Traceability). Recommendation: add a TST with `**Validates:** REQ-006` via `/gse:tests`, or retire the requirement with a DEC. | REQ-006 |

**Why the first run said "No problem found", and that sentence would have been false.** Before the carry-over,
the same command on the same project returned `"findings": []`. The reason is not that the project was clean:
`sprint-05/reqs.md` had lost REQ-006's `**Priority:**` bullet, `project-audit.py` parses that bullet into
`priority: None`, and every consumer of that field skips a non-`must` — so a `Must` requirement with 0 of 3
criteria and no verifier was invisible to the check designed to find it. Parsed directly, the sprint-5 file
yields `REQ-006 … 'priority': None`. Sprint 4 did report it (`sprint-04/alignment.md:37`, `AUD-002`), which is
what makes this a regression rather than a standing limitation.

Both outputs, abridged to the fields that matter (full JSON in the activity report):

```
# before the carry-over  (2026-12-11T08:47:37Z)  exit code 0
  "checks": ["traceability"],
  "findings": []

# after the carry-over   (2026-12-11T08:51:55Z)  exit code 1
  "findings": [ { "id": "AUD-001", "severity": "MEDIUM", "category": "traceability",
    "title": "Must REQ without TST: REQ-006",
    "detail": "REQ-006 (priority Must, status approved) in docs/sprints/sprint-06/reqs.md is not
      validated by any TST in docs/sprints/ or docs/archive/ (per spec §P6 — Traceability).", …
```

**The finding is genuine and must not be softened:** REQ-006 is `Must`, it has **0 of 3 criteria verified**, no
verifier exists, and `DEC-010` merely accepts the gap for sprint 5. `DEC-010`'s own review trigger names
sprint 6: schedule `TASK-004`, or retire the requirement with a `DEC` — not defer it a third time.

The same claim is also carried by REQ-101: **c2b (the home product runs natively on x86_64) is unverified**, and
REQ-101's `Delivery` records criterion 2 as **not met** (`DEC-015`). REQ-101 does not produce a second finding
only because criterion 1 is validated by TST-020; the unverified clause is visible in the file, not in the check.

## Design overview changes

_Changes this sprint to the carried-over overview sections of design.md — one line each._

- **Architecture Overview** — the course shape gains a **persistent volume at `/data`** and a post-deployment command (seed + `GSE-ARCH`/`GSE-MEM` probe), DEC-012; the application process gains two HTTP middlewares and adds no state.
- **Component Diagram** — `app/validation.py` (sprint 4) and the two middlewares are in the carried diagram; `deploy/coolify.json` and `deploy/check_live_config.py` are new components of the deployment layer (DEC-017).
- **Interface Contracts** — `POST /recipes` gained a `507` refusal at `MAX_RECIPES`; two cross-cutting responses are new (`403` cross-site, `413` oversized body); the deploy contract (`deploy/`) and TST-033's amended operator contract (DEC-016) are documented.
- **Data Model** — **no change**: the schema is exactly sprint 2's; sprint 5 changed where the file lives (a volume), not what it holds.
- **Shared State** — the recipes table now survives a container replacement because `/data` is a volume; the marker row and the deploy record are formalized as shared state between deploy phases and between the sprint's artefact and its parser.
- **Technology Choices** — **no runtime dependency added**; the deployment's configuration (volume, post-deploy command) is versioned in the repository and checked against the live application.

## Carried open questions

_Open questions still `status: pending`, carried into the next sprint's reqs.md / design.md._

| OQ ID | Question | From file |
|---|---|---|
| — | none — no sprint artefact contains a `## Open Questions` section; `OQ-advisor-2` was resolved by DEC-006 (mode changed to Full) | — |

## REQ id guard

No REQ id lost: OK — all nine ids (`REQ-001…006`, `REQ-101…103`) present in `docs/sprints/sprint-06/reqs.md`,
none retired, none reused. No override `DEC-` was needed.

_Field-level note (not a lost id, and not silence):_ REQ-006's `**Priority:**` bullet was lost during sprint 5
and restored here — see *Summary*. The check that should have caught the loss was blind to it for exactly one
sprint, which is reported in `compound.md` (Axe 2, M8/T1) rather than repaired inside the audit tool by this run.
