---
gse:
  type: release
  sprint: 6
  branch: gse/sprint-06/integration
  status: approved
  version: "0.1.4"
  tag: v0.1.4
  commit: "see the tag — git rev-parse v0.1.4"
  created: "2026-12-11"
  updated: "2026-12-11"
  traces:
    implements: [TASK-015, TASK-018]
---

# Release Notes — 0.1.4

## Overview

Sprint 6 adds the one end-user request that needed no new data and no cloud: **propose a recipe from the
ingredients you have**. It also closes the gap advisor #5 found — the public instance now runs code that refuses
a cross-site write, verified on the host. The review that followed found 19 problems, 18 of them blocking; all 18
are fixed in this release.

## What's New

### Features

- **Propose a recipe from what is in the kitchen** — type the ingredients one per line; complete matches come
  first, then partials with the missing ingredients named, at most 25 with the remainder stated (TASK-015,
  REQ-007, REQ-104).

### Improvements

- **The proposal is bounded** — one SQL prefilter, a read budget of its own (not the write ceiling), one render
  budget for complete and partial matches alike, and the selection cap applied to the **selections**, not to the
  query parameters (`RVW-101/102/105`).
- **The ingredient normaliser is a shared, tested function** — closed unit and article lists, per-token
  singularisation including `-oes → -o`, asserted directly by `TST-042b`.
- **The write cap is atomic** — one `INSERT … WHERE (SELECT COUNT(*)) < cap`, so two concurrent writes cannot
  exceed it (`RVW-111`).

### Bug Fixes

- **The public instance refused nothing from another origin** — it ran `7ddc3cd`, one commit before the fix
  (advisor #5). `bb9e117` is deployed and `TST-045` now observes **403** where it observed **404** (TASK-018).
- **Four tests could not fail** — the normalisation test passed with a no-op; the ordering fixture could not tell
  the sort keys apart; the i18n key set was derived from the dictionary it checked; nothing measured the cap.
- **`fold` no longer drags sqlite3 into a pure module**; `REQ-007` c6 and the implemented rule set now say the
  same thing, with a reason per form.

## Breaking Changes

| Change | Migration Steps |
|---|---|
| `GET /propose` is new | none |
| A request with more than 20 selections, or one selection over `MAX_FIELD`, answers `400` | none; the page cannot produce either |
| Neither `Origin` nor `Referer` is required — a cross-site write is `403` | scripts posting without an `Origin` header are unaffected |

## Quality Summary

| Metric | Value |
|---|---|
| Test coverage | **90.76 %** (floor 87) |
| Tests passed | **49 passed, 0 failed** (68 visual deselected by design) |
| Review findings open | **1 LOW** (`RVW-114`); 18 of 19 fixed |
| Health score | **8.1** |
| Security findings | 0 open; the cross-site guard is verified on the host |

## Known Issues

| Issue | Severity | Workaround |
|---|---|---|
| `REQ-006` — the home instance — **0 of 3**, third sprint (`DEC-020`) | HIGH for the product | `TASK-004`; sprint 7 delivers it or retires it |
| `REQ-101` c2b (home product native x86_64) unverified | HIGH | as above |
| `e2e container` level unexecuted, second sprint (`DEC-026`, `TASK-011`) | MEDIUM | run where Docker authenticates |
| `RVW-114` (LOW): two assertions pass on empty renders | LOW | `/gse:fix --severity LOW` |
| Deploy evidence expires with the course host (`RVW-095`) | MEDIUM | re-verify or retire `REQ-103` at course end |

## Dependencies

| Dependency | Version | Change |
|---|---|---|
| fastapi / jinja2 / uvicorn | as locked | none |
| python | 3.12 | none |

## Installation / Upgrade

```bash
uv sync --frozen && DATA_DIR=./data uv run uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Contributors

- The user (scope, decisions, the two actions the agent could not perform)
- The agent (implementation, tests, review, records)

## Sprint History

| Sprint | Goal | Items Completed |
|---|---|---|
| 1 | Adopt and document; first working app | 3 |
| 2 | Search, seed data, container persistence | 3 |
| 3 | Design system, two sessions on one store | 2 |
| 4 | Deliver, then repair the review | 1 delivered |
| 5 | Put the app online and make the evidence trustworthy | 1 delivered |
| 6 | Make the demo true, then propose a meal from the cupboard | 2 delivered |

## Notes

The deployed `bb9e117` was **unreviewed when it shipped** — it is 15 commits past `v0.1.3` and was serving while
the review's five HIGH findings were open. This release is the reviewed build; redeploying it is the next step
(`/gse:deploy`), not part of delivery.
