---
gse:
  id: TCP-007
  type: test-campaign
  title: "Delivery gates after the MEDIUM pass — pytest and visual"
  sprint: 3
  status: done
  created: "2026-12-10"
  author: agent
  traces:
    derives_from: [TASK-005, TASK-007]
    validates: [REQ-002, REQ-004, REQ-101, REQ-102]
---

# TCP-007 — delivery gates, post-fix

Supersedes TCP-006 for delivery evidence: the MEDIUM pass rewrote the visual harness (20 → 68 cases) and
added the policy tests, so both campaigns were re-run against `c3c1e02`.

## 1. Default suite — integration + policy

```
$ uv run pytest -q
TOTAL               229     22    90%
27 passed, 68 deselected in 4.49s
```

Covers TST-001…027 and TST-032, including the two policy tests: the coverage floor is declared in exactly
two agreeing places, and Playwright is absent from the runtime and dev groups.

## 2. Visual suite — `tests/visual/run.sh`

```
$ tests/visual/run.sh
....................................................................     [100%]
68 passed, 27 deselected in 14.96s
```

5 routes (`/`, `/recipes/{id}`, `/new`, `/recipes/{id}/delete`, a 404) × 3 viewports, and the three main
routes in three UI languages — 68 cases for the two layout properties plus the readability and
language-switch checks.

**When:** 2026-12-10T12:17:34Z · HEAD `c3c1e02` · Python 3.12.16 · Chromium headless 159

## Levels executed against the strategy

| Declared level | Campaign | Covered |
|---|---|---|
| policy | this campaign (TCP-007) | ✅ |
| e2e (visual) | this campaign section 2 | ✅ |
| e2e (container) | TCP-006 / TCP-001 | ✅ |

## Still not covered

- **REQ-101 criterion 2** (the ARM64 build) — deferred to the first course deploy, tracked as TASK-008.
- `/recipes/{id}/edit` — the only route outside the visual matrix.
- `app/main.py:111-112` (`GET /new`) is exercised by the browser suite but not by pytest, so the coverage
  number does not see it.
