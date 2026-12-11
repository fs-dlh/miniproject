---
gse:
  type: alignment
  sprint: 6
  branch: gse/sprint-06/integration
  traces:
    derives_from: [PLN-005]
    decided_by: []
  status: draft
  created: "2026-12-11"
  updated: "2026-12-11"
---

# Alignment — Sprint 6

> Written by `/gse:compound` Step 4.5 — Sprint Consolidation (Full mode), after the next sprint's starting
> files were seeded in `docs/sprints/sprint-07/`. It checks that requirements and tests still agree across the
> whole project (all sprints, archive included). Read by the next `/gse:plan` Step 0.7 as an Inform display.

## Summary

| Measure | Count |
|---|---|
| REQs active (end of sprint) | **11** — REQ-001…007 (functional), REQ-101…104 (non-functional) |
| REQs added this sprint | **2** — REQ-007 (propose a recipe from the ingredients she has), REQ-104 (a proposal answers quickly on the course container) |
| REQs changed this sprint | **1** — REQ-103 (`Changed: sprint 6`): criterion 3 restated against the live foreign-`Origin` probe (`TST-045`), and the redeploy scheduled as `TASK-018` because the running instance was behind `v0.1.3` |
| REQs retired this sprint | **0** — no REQ has ever been retired; no id has been reused |
| TSTs added this sprint | **5 declared** — TST-041 (ranking, complete before partial), TST-042 (closed normalisation rule set), TST-043 (three languages), TST-044 (the bounds), TST-045 (live foreign-`Origin` probe). **5 undeclared variants** also exist in the tree — TST-041b, TST-042b, TST-042c, TST-044b, TST-044c (`tests/test_propose.py:54-217`) — declared in no sprint's strategy and in none of `pyproject.toml → [tool.gse] declared_tsts` |

_Feature slugs inferred during carry-over (REQs that had none):_ **none** — all 11 ids carry a `**Feature:**`
bullet (`recipe-crud`, `find-and-read`, `shared-store`, `ui-languages`, `demo-data`, `home-instance`,
`propose-recipes`, `deployment-limits`, `test-evidence`, `public-instance`; `propose-recipes` is shared by REQ-007
and REQ-104).

_Carry-over facts, stated rather than silent (none of them changes a requirement):_

- **REQ-006 is 0 of 3, `Must`, with no verifier — for the third sprint.** `DEC-020` records the third deferral and
  binds sprint 7: deliver `TASK-004` or retire `REQ-006` with a DEC. `REQ-101` c2b is the same claim and is
  equally unverified.
- **REQ-104's evidence is recorded twice and the two records disagree** — the matrix row and the `Traces` bullet
  say *unmeasured / unverified* at the cap; the Quality Coverage row and the closing paragraph say *✅ c1–c2* on
  `TST-044c`. The test asserts `< 2.0 s` on the test client (`tests/test_propose.py:203`), not the **500 ms on the
  course container** that c1 names, and **no campaign records a `TST-044c` run**, which c2 requires. The ✅ is
  carried as written in `sprint-07/reqs.md` with a pointer to this fact, not deleted.
- **REQ-007 c3's "always counted" is false above 2 000 matching rows**: `READ_LIMIT = 2000`
  (`app/propose.py:28`) against `MAX_RECIPES = 5000`. Recorded in `compound.md` (Axe 1, *Technical Debt*); the
  requirement was not edited to match the code.
- **REQ-103's PASS expires with the course host** (`RVW-095`). Re-verify or retire at course end.

## Requirements ↔ Tests

_Finding of the `traceability` check (`python3 .opencode/tools/project-audit.py --check traceability --json`),
run twice in this activity — before the seeded `sprint-07/reqs.md` existed, and after it replaced
`sprint-06/reqs.md` as the "latest" requirements file. Both runs agree; the detail line moved from
`sprint-06/reqs.md` to `sprint-07/reqs.md` and nothing else changed._

| Severity | Finding | IDs |
|---|---|---|
| MEDIUM | `AUD-001` **Must REQ without TST: REQ-006** — priority Must, status approved, not validated by any TST in `docs/sprints/` or `docs/archive/` (spec §P6 — Traceability). Recommendation: add a TST with `**Validates:** REQ-006` via `/gse:tests`, or lower its priority | REQ-006 |

Verbatim, after the seed (`2026-12-11T10:42:26.899747+00:00`, exit code 1):

```json
{
  "audit_version": "0.2.0",
  "timestamp": "2026-12-11T10:42:26.899747+00:00",
  "project_root": "/home/ycta/ai4se/miniproject",
  "phase": "Phase 1 deterministic (checks 1-16)",
  "checks": [
    "traceability"
  ],
  "findings": [
    {
      "id": "AUD-001",
      "severity": "MEDIUM",
      "category": "traceability",
      "title": "Must REQ without TST: REQ-006",
      "detail": "REQ-006 (priority Must, status approved) in docs/sprints/sprint-07/reqs.md is not validated by any TST in docs/sprints/ or docs/archive/ (per spec \u00a7P6 \u2014 Traceability).",
      "evidence": "no **Validates:** / **Implements:** / frontmatter validates: link to REQ-006",
      "recommendation": "Add a TST with **Validates:** REQ-006 via /gse:tests, or lower its priority.",
      "auto_fixable": false,
      "fix_command": null
    }
  ]
}
```

**This is the second consecutive sprint in which the only finding is the same `Must` requirement, and it is
genuinely worse than a repeat: the sprint that was supposed to decide it deferred it instead.** `AUD-001`
appeared in `sprint-05/alignment.md` with `DEC-010` accepting the gap for one sprint. `DEC-020` now makes sprint 7
binary. The finding is not softened here: 0 of 3 criteria, no verifier, the card's own purpose, three sprints.

**What the check cannot see, and therefore what this report adds** (all sourced in `compound.md`, Axe 2 M4/M5):

1. **A ✅ printed beside an *unmeasured* row in the same file.** `reqs.md:279` and `:290` against `:251` and
   `:270`. `project-audit.py` parses `**Priority:**` bullets and TST links; it reads neither an evidence claim nor
   the Quality Coverage table. Proposal **MU-6** would make it deterministic.
2. **A test that certifies a different claim from the requirement's.** `REQ-104` c1 asks for 500 ms at the cap on
   the course container; `TST-044c` asserts 2 s on the test client. `TCP-015` records 46 tests at `c15bcc4`
   (before the fixes); no campaign records the 49-pass run the release quotes.
3. **A requirement the implementation contradicts above a threshold** — `REQ-007` c3 and `READ_LIMIT`.
4. **Two TSTs that exist only as functions** (`TST-042c`, `TST-044c`). `REQ-102` c1 checks declared→defined; the
   reverse direction, defined→declared, is unchecked.

## Design overview changes

_Changes this sprint to the carried-over overview sections of design.md — one line each. "At carry-over" marks a
correction applied while seeding `sprint-07/design.md`, not in sprint 6._

- **Architecture Overview** — one new read-only page (`/propose`) computed from the existing store; no new
  service, no new state, no new dependency.
- **Component Diagram** — `app/propose.py` (`normalise`, `propose`, the three bounds) added, **at carry-over**:
  `RVW-110`'s second remedy ("update the overview in the same sprint") was not applied in sprint 6, so the
  module shipped and the diagram did not name it. The dependency sentence gains `main → propose → text`.
- **Interface Contracts** — `GET /propose` added to the HTTP table with its three `400` cases, **at carry-over**
  (sprint 6 shipped the route and left it out of the contract). The `app/db.py` table gains
  `ingredients_index`, `add_recipe_within_cap` and `has_recipes`; a new table documents `app/propose.py`'s two
  pure functions. The route's position outside both middlewares is stated, with its only real bound
  (`READ_LIMIT`) and the correctness limit that bound creates.
- **Data Model** — **no change**: no table was added in sprint 6; the three future tables (`DES-012`…`DES-014`)
  stay marked as designed and not built.
- **Shared State** — the proposal selection is added as **URL state only** (a repeated `with=` parameter,
  deliberately not stored, so two tabs cannot disagree); no application state was added.
- **Technology Choices** — **no runtime dependency added**; one row added for ingredient matching (a closed
  normalisation rule set over the existing `search_text`, chosen over fuzzy/edit-distance matching and over an
  open unit list).

## Carried open questions

_Open questions still `status: pending`, carried into the next sprint's reqs.md / design.md._

| OQ ID | Question | From file |
|---|---|---|
| — | none pending — `OQ-004`, `OQ-005` and `OQ-006` were resolved at sprint 6's DESIGN (`DEC-023`, `DEC-024`, `DEC-025`) and are not carried; `OQ-advisor-2` was resolved by `DEC-006` | — |

_One deliberate exception, recorded rather than filed as an OQ:_ **`preview.md:123-124` states the ranking rule
backwards** ("the shorter ingredient list wins") against `REQ-007` c3's descending order and the code
(`app/propose.py:96`). The user approved that sentence. Sprint 7 should either correct the sentence or open an OQ
if shorter-first was what was wanted — not silently overwrite an approved artefact. See `compound.md` Axe 1.

## REQ id guard

No REQ id lost: OK — all 11 ids (`REQ-001…007`, `REQ-101…104`) present in `docs/sprints/sprint-07/reqs.md`, none
retired, none reused. The `traceability` check reports no HIGH finding, so no override `DEC-` was needed and none
was recorded.

_Field-level notes (not lost ids, and not silence):_

- `REQ-006`'s `**Priority:** Must` bullet is present and parsed — the sprint-5 regression that made the check
  blind for one sprint did not recur, and `AUD-001` fires on it again as it should.
- `REQ-104`'s two contradictory evidence records are carried **as written**, with a pointer to the fact above.
  Correcting them is a sprint-7 act with a run behind it, not a carry-over edit.
- The `sprint-07/reqs.md` frontmatter is `status: seeded` with `carried_from: 6`; the first activity that edits
  it sets `status: draft`. `docs/sprints/sprint-07/design.md` and `test-strategy.md` are seeded the same way.
