---
gse:
  id: TCP-010
  type: test-campaign
  title: "pytest suite — sprint 4 delivery"
  sprint: 4
  status: done
  created: "2026-12-10"
  author: agent
  traces:
    derives_from: [TASK-006]
    validates: [REQ-005, REQ-102]
---

# TCP-010 — delivery evidence, sprint 4

Supersedes TCP-009: the MEDIUM fix pass rewrote `tests/test_policy.py`, added `app/text.py` and reordered the
seed, so the earlier campaign no longer describes the tree being delivered.

```
$ uv run pytest -q
TOTAL               243     24    90%
31 passed, 68 deselected in 4.65s
```

**When:** 2026-12-10T13:33:48Z · HEAD `eef3c6d` · Python 3.12.16

## Levels executed

| Level | Campaign | Covered |
|---|---|---|
| integration (TST-001…019, 021…026, 035, 036) | this campaign | ✅ |
| policy (TST-027, TST-034, TST-037) | this campaign | ✅ |
| e2e visual (TST-028…031) | TCP-007 / `tests/visual/run.sh` | ✅ |
| e2e container (TST-020) | TCP-008 | ✅ |
| **deploy (TST-033)** | **none — the deploy was deferred** | ❌ (DEC-009) |

## What this campaign does not cover

- **TST-033** exists and its refusals are proven, but phases 1–2 need a deployed URL. REQ-103 and REQ-101
  criterion 2 ship **deferred**, not delivered.
- `GET /new` is exercised by the browser suite but not by pytest, so the coverage number does not see it.
- `/recipes/{id}/edit` remains outside the visual matrix.
- The visual module reports as **1 skipped** in any environment without the `visual` group (RVW-069).
