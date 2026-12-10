---
gse:
  id: TCP-003
  type: test-campaign
  title: "pytest suite — pre-delivery, after the fix passes"
  sprint: 2
  status: done
  created: "2026-12-10"
  author: agent
  traces:
    derives_from: [TASK-002, TASK-003]
    validates: [REQ-001, REQ-002, REQ-003, REQ-004, REQ-005, REQ-101]
---

# TCP-003 — pre-delivery pytest run

Supersedes TCP-002 as delivery evidence: the fix passes changed `app/db.py`, `seed.py` and the templates
*after* TCP-002 ran, so that campaign no longer described the code being delivered (DELIVER Step 1.5,
Guardrail 3 — stale evidence).

**Command**

```
$ uv run pytest -q
.........................                                                [100%]
25 passed in 1.91s
```

**When:** 2026-12-10T10:57:29Z · **HEAD:** `0b9925c` · Python 3.12.16

## Levels executed

| Level | Tests | Campaign |
|---|---|---|
| integration (pytest) | 25 | this campaign (TST-001…019, TST-021…026) |
| e2e (bash + docker) | 3 assertions + negative control | TCP-001 re-run on the same code (`tests/e2e/container_check.sh`) |

## Known gaps carried into delivery

- Visual claims (44 px, no horizontal scroll) — manual screenshots only.
- No coverage percentage — `pytest-cov` is not installed (TASK-005).
- 16 carried TSTs (TST-001…016) still have no `TST-NNN` string in the test file (RVW-019, LOW).
