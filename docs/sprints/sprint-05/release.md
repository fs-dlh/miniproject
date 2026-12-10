---
gse:
  type: release
  sprint: 5
  branch: gse/sprint-05/integration
  status: approved
  version: "0.1.3"
  tag: v0.1.3
  commit: "see the tag — git rev-parse v0.1.3"
  created: "2026-12-10"
  updated: "2026-12-10"
  traces:
    implements: [TASK-010]
---

# Release Notes — 0.1.3

## Overview

Sprint 5 did two things: it put the app online, and it made the record of that deployment checkable by
something other than the person who wrote it. The public instance is live at
`https://miniproject-v01.gse.streamtex.org` and REQ-103 is verified there (TCP-013). The review that followed
found 28 problems — one CRITICAL — almost all of them in the *evidence*, not the code; all 24 blocking ones are
fixed.

## What's New

### Features

- **The app is publicly deployed** — a real ARM64 container on the course host, seeded, with `/data` on a
  persistent volume (TASK-010, REQ-103). Verified across a container replacement, not just a restart.
- **The deployment is versioned configuration** — `deploy/coolify.json` and `deploy/check_live_config.py`
  compare the repository against the running application and fail on drift (DEC-017).

### Improvements

- **The write path is bounded** — a field over 8 KiB is refused, a request body over 32 KiB is refused before
  parsing, and the store stops at 5000 recipes; all three are environment-overridable (TST-039, DEC-014).
- **The deploy evidence is enforced** — `TST-038` parses every live deploy record and rejects a missing field,
  a phase that does not straddle the redeploy, identical containers, or a replacement that did not seed from a
  non-empty volume. It carries its own negative control (RVW-075).
- **`TST-033` is host-bound and non-destructive** — it requires `EXPECTED_HOST`, writes an unguessable nonce
  into the marker title, and `verify` no longer deletes the evidence it just checked (DEC-016).
- **Every state timestamp is derived** from git or the write clock; estimates are labelled (RVW-073).

### Bug Fixes

- **Cross-site writes are refused** — any page could previously POST `/recipes/<id>/delete` on the public
  instance (TST-040, RVW-087).
- **The dashboard counted none of sprints 1–4 and double-counted sprint 5** — the parser only knew one finding
  format, and a dimension scoring exactly `0.0` silently vanished from the radar (D1, methodology feedback).
- **The review's other 21 findings** — stale requirement fields, a false premise in DEC-010, a `name-scoped`
  claim that was not a control, and four `MEDIUM` defects in `deploy_check.sh`.

## Breaking Changes

| Change | Migration Steps |
|---|---|
| `POST` bodies over 32 KiB are refused (`413`) | set `MAX_BODY_BYTES` if a legitimate form needs more |
| Text fields over 8 KiB are refused (`400`) | set `MAX_FIELD` |
| The store stops at `MAX_RECIPES` (default 5000) with `507` | set `MAX_RECIPES` |
| `tests/e2e/deploy_check.sh` requires `EXPECTED_HOST` | pass it; a mismatched host is refused |
| `deploy_check.sh verify` no longer deletes the marker | run `clean` after recording the evidence |
| Cross-origin `POST`s are refused (`403`) | none for normal use; `curl` and scripts that send no `Origin` still work |

## Quality Summary

| Metric | Value |
|---|---|
| Test coverage | **90.18 %** (floor 87) |
| Tests passed | **40 passed, 0 failed** (68 visual deselected by design) |
| Review findings open | **4 LOW** (RVW-097…100); 24 of 28 blocking fixed |
| Health score | **8.6** — up from 6.1 measured with 24 findings open |
| Security findings | 1 HIGH (unbounded public writes) + 2 MEDIUM (CSRF, token file permissions) — all fixed |

## Known Issues

| Issue | Severity | Workaround |
|---|---|---|
| `REQ-006` — the home instance — has **0 of 3** criteria verified (DEC-010) | HIGH for the product | TASK-004 in the pool; the card's purpose is not yet met |
| `REQ-101` c2b (home product native x86_64) is unverified; c2 is recorded as **not met** (DEC-015) | HIGH | same as above |
| The **e2e container level did not run**: Docker's credential helper cannot decrypt its GPG key locally (DEC-018) | MEDIUM | `TASK-011`; the same image built and passed on the course server |
| The deploy evidence **expires with the course host** (RVW-095) | MEDIUM | re-verify or retire REQ-103 at course end |
| Four LOW findings remain (RVW-097…100) | LOW | tracked; `/gse:fix --severity LOW` |

**Delivery note, stated rather than hidden:** `main` and the integration branch were identical at delivery,
because `main` was fast-forwarded after every activity during the sprint. The `--no-ff` sprint-boundary merge
therefore **did not create a commit**, and `gse-backup/sprint-05-pre-main-merge` points at the delivered commit
itself — so it cannot roll the sprint back. This is a P12 deviation and is recorded here rather than presented
as a clean delivery boundary.

## Dependencies

| Dependency | Version | Change |
|---|---|---|
| fastapi / uvicorn / jinja2 | as locked | none |
| python | 3.12 | none |
| Docker base image | `python:3.12-slim` | none |

## Installation / Upgrade

```bash
# Home instance (no Docker):
uv sync --frozen
DATA_DIR=./data uv run uvicorn app.main:app --host 0.0.0.0 --port 8000

# Course deployment, as configured in deploy/coolify.json:
#   persistent volume at /data, post-deployment command seeds then probes
uv run python deploy/check_live_config.py      # exits non-zero on drift from the committed config
```

## Contributors

- The user (scope decisions, credentials, the one action the agent could not perform)
- The agent (implementation, evidence, review)

## Sprint History

| Sprint | Goal | Items Completed |
|---|---|---|
| 1 | Adopt and document the project; first working app | 3 |
| 2 | Search, seed data, container persistence | 3 |
| 3 | Design system, two sessions on one store | 2 |
| 4 | Deliver, then repair what the review found | 1 delivered, 5 deferred |
| 5 | Put the app online and make the evidence trustworthy | 1 delivered, 24 findings fixed |

## Notes

- The strongest line in the deployment evidence is not the pass/fail table: it is the replacement container
  printing `Nothing to do: /data/recipebox.db already holds recipes`, which is only possible if the same volume
  was mounted.
- The sprint produced the project's worst integrity defect (invented timestamps, RVW-073) and the mechanism that
  now prevents it (`TST-038`). Both should be read together.
