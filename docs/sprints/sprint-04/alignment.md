---
gse:
  type: review
  sprint: 4
  branch: gse/sprint-04/integration
  status: reviewed
  created: "2026-12-10"
  updated: "2026-12-10T17:30:00Z"
  traces:
    derives_from: [PLN-003]
---

# Alignment report — Sprint 4

## Summary

Nine active requirements carried into sprint 5 unchanged. Sprint 4 changed none of them and added none; it
delivered the **verifiers** for two of them and closed five carried findings. The traceability audit now reports
**one** problem instead of two — and the one it found on first run was a false positive caused by the way the
test strategy wrote its bullets.

## Requirements ⇄ Tests

| | |
|---|---|
| Active REQs | 9 (REQ-001…006, REQ-101…103) |
| Added this sprint | 0 |
| Changed this sprint | REQ-101 (`c2` stayed deferred), REQ-102 (c1 criterion + Delivery note) |
| Retired | 0 |
| TSTs added | TST-033, TST-034, TST-035, TST-036, TST-037 (5) |

**Problems found by `project-audit.py --check traceability` (first run of the sprint):**

- `AUD-001` REQ-103 had no validating TST — **false positive**, caused by the strategy writing
  `- **Level:** … · **Validates:** …` on **one line**, which the parser does not read. Fixed by splitting the
  bullets; REQ-103 now resolves through TST-033. (Same writer/reader mismatch as sprint 2's table format.)
- `AUD-002` REQ-006 (Must, 0/3 verified) has no TST — **genuine**, and expected: its verifier arrives with
  TASK-004. It stays visible rather than being hidden by a lowered priority.

## Design overview changes

`app/validation.py` recorded as **DES-008**; DES-007 restated (the policy test reads the shipped manifest);
sprint 5 carries a pointer table instead of a single overview — the split across sprints 2–4 is named there so
the next DESIGN can merge it deliberately.

## Carried open questions

None. No `## Open Questions` section is pending in any sprint artefact.

## REQ id guard

**No REQ id lost: OK.** all nine ids present in the seeded `sprint-05/reqs.md`, none retired, none reused.
