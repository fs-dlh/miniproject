---
gse:
  type: release
  sprint: 4
  version: "0.1.2"
  tag: "v0.1.2"
  commit: "384176f"
  created: "2026-12-10"
  updated: "2026-12-10T17:10:00Z"
  traces:
    implements: [TASK-006]
    defers: [TASK-010, REQ-103, REQ-101]
---

# Release v0.1.2 — Sprint 4

## Overview

A patch release that makes the project's own evidence honest. Five review findings closed, the input rules
extracted into a module the CLI can use, and a deploy check written — but **the first deploy itself was
postponed**, so the public instance, the ARM64 build and REQ-103 ship **deferred, not delivered**.

## What's New

### Features
- **`tests/e2e/deploy_check.sh` (TST-033)** — a two-phase check for the public instance: asserts HTTPS 200 and
  the sample titles, creates a marker, then after a redeploy asserts **that exact marker** survived and deletes
  it. It refuses non-HTTPS and any address that is not globally routable — a whitelist, because a blacklist let
  Tailscale's `100.64.0.0/10` through. (TASK-010, REQ-103)

### Improvements
- **`app/validation.py` (DES-008)** — `clean_recipe` and `InvalidRecipe` moved out of the router, so `seed.py`
  can validate its fixtures without importing a module that builds the app. The seed is no longer a second,
  unvalidated write path. (RVW-017)
- **`app/text.py`** — `lines()` moved out of the SQL module; validation no longer depends on `db`.
- **A gate that cannot be faked** — `TST-034` now requires a test *definition* per declared TST id, read from
  `pyproject.toml → [tool.gse] declared_tsts`, a file that ships with the image. `TST-037` keeps the manifest
  and the strategies in step. (RVW-019, RVW-055, RVW-056)

### Bug Fixes
- The seed validates **after** checking emptiness, so a bad fixture on a populated database is a no-op instead
  of an abort. (RVW-070)
- `TST-035` asserts the half-emptied demo boundary: delete one sample, re-seed, nothing returns.

## Quality Summary

| Metric | Value |
|---|---|
| Tests | **31 passing**, 68 visual cases passing separately (TCP-010, TCP-007) |
| Coverage | **90 %** of `app/` + `seed.py`, floor 87 % enforced by the image build |
| Container | builds and serves; **32 collected, 30 passed, 2 skipped**, 90.83 % (RVW-056) |
| Requirements | 7 of 9 active REQs have a verifier; **REQ-006 0/3**, **REQ-103 deferred** |
| Review findings | 20 raised (4 HIGH, 14 MEDIUM, 2 LOW) · **18 fixed** · 2 LOW open |
| Health at close | see `status.yaml` (health is computed at delivery) |

## Known Issues

1. **The first deploy has not happened.** TASK-010 was deferred on 2026-12-10 because it needs a paid Hetzner
   instance. Consequently **REQ-103 (public reachability) and REQ-101 criterion 2 (ARM64 build) are deferred**,
   and the deploy test level has never run. Recorded as **DEC-009**.
2. **The home instance has never run** — REQ-006 is 0 of 3 criteria verified; its verifier arrives with TASK-004.
3. **Two LOW findings open** — the seed's error message leaks an internal key (RVW-071), and "four guards proven"
   was claimed without a recorded campaign (RVW-072); the guards do pass on execution.
4. **The visual suite is permanently manual** — accepted by the user on 2026-12-10 (**DEC-008**); Playwright never
   enters the image, and `TST-032` fails if it tries.
5. **`create_app()` still runs at import** in `app/main.py` (needed by `uvicorn --reload`), so importing the web
   module creates a database. Noted, not fixed (RVW-062, partial).

## Sprint History

- **Sprint 1** — adopted baseline. **Sprint 2** — demo data + container persistence (v0.1.0). **Sprint 3** —
  coverage gate + browser-verified layout (v0.1.1). **Sprint 4** — goal: *"put the app where the demo runs"*;
  delivered 1 of 3 points: the deploy check, the validation module, five findings closed, the deploy postponed.
