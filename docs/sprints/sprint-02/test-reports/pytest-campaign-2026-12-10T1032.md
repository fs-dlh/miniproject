---
gse:
  id: TCP-002
  type: test-campaign
  title: "pytest suite — sprint 2"
  sprint: 2
  status: done
  created: "2026-12-10"
  author: agent
  traces:
    derives_from: [TASK-002, TASK-003]
    validates: [REQ-001, REQ-002, REQ-003, REQ-004, REQ-005]
    implements: [DES-001, DES-002, DES-003]
---

# TCP-002 — pytest suite, sprint 2

Recorded after review finding RVW-001: the earlier `test_evidence` entries in `backlog.yaml` cited a
`TCP-002` that did not exist, with a timestamp no run produced. This file is the real campaign.

**Command**

```
$ uv run pytest -q
...................                                                      [100%]
19 passed in 1.68s
```

**When:** 2026-12-10T10:32:23Z · **Where:** repo root, branch `gse/sprint-02/integration` · Python 3.12.16

## Coverage of this campaign

| Level | Tests | Scope |
|---|---|---|
| integration (pytest) | 19 | `tests/test_app.py` (TST-001…016), `tests/test_seed.py` (TST-017…019) |

## Not covered by this campaign

- **The container** — that is TCP-001 (`tests/e2e/container_check.sh`, TST-020), run separately.
- **`seed.main()` and `settings.db_path()`** — no test executes them (RVW-003). The 19 green tests say
  nothing about the command the operator types before a demo.
- **Visual claims** (44 px tap targets, no horizontal scroll) — manual screenshots only.
- **Coverage percentage** — `pytest-cov` is not installed; no figure is claimed.
