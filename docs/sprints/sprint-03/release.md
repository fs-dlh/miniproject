---
gse:
  type: release
  sprint: 3
  version: "0.1.1"
  tag: "v0.1.1"
  commit: "c70a3a2"
  created: "2026-12-10"
  updated: "2026-12-10T13:30:00Z"
  traces:
    implements: [TASK-005, TASK-007]
---

# Release v0.1.1 — Sprint 3

## Overview

Sprint 3 shipped no new feature and closed two evidence gaps that made earlier claims unverifiable: the
test suite now reports and enforces a coverage floor, and the layout claims of REQ-002 are measured in a
real browser instead of asserted from a stylesheet. Both changes promptly found real defects — a 95×29 px
tap target and a test that could never fail.

## What's New

### Features
- **Coverage gate** — `pytest-cov` measures `app/` + `seed.py`; the floor is **87 %**, owned by
  `pyproject.toml → [tool.gse] coverage_floor` and enforced by the image build (`TEST_CMD`). Measured
  **90.39 %**. `TST-027` fails if the floor and its enforcement point disagree, or if it returns to the
  global `addopts` where a single-file run would trip it. (TASK-005, REQ-102)
- **Browser-verified layout** — `tests/visual/run.sh` drives Chromium over 68 cases: `/`, `/recipes/{id}`
  and `/new` in en/fr/tr, plus the delete page and a 404, at 360×640, 768×1024 and 1280×800. It checks
  document *and* per-element overflow, and the rendered bounding box of every visible control.
  (TASK-007, REQ-002)

### Bug Fixes
- **The header brand link was 95×29 px** — the only control under the 44 px rule, undetected for two
  sprints because the old test asserted a CSS string rather than a rendered box. (RVW-032/TST-029)
- **`TST-031` could never fail** — it ended in `or <truthy expression>` and loaded the wrong recipe. It now
  compares the French recipe's title and ingredients before and after the language switch.
- **The policy test broke the image build** — it read `.gse/config.yaml`, which `.dockerignore` excludes, so
  every `docker build` would have failed at collection while the host suite stayed green. Caught by the
  delivery-integrity pass; the floor moved to a file that ships. (TCP-008)

### Improvements
- `.list a` gained `min-width: 44px`; recipe-title targets no longer depend on the title's length.
- The visual harness logs to a file, bounds every wait, uses a per-test browser context and an explicit
  environment allow-list, and refuses a responder that is not the app.

## Quality Summary

| Metric | Value |
|---|---|
| Tests | **27 pytest passing** (incl. 2 policy) · **68 visual cases passing** (TCP-007) |
| Coverage | **90.39 %** of `app/` + `seed.py`, floor 87 % |
| Container | builds and serves; all gates PASS; **38.62 MiB** RSS (TCP-008) |
| Requirements with a test | 6/7 — REQ-101 criterion 2 is deferred to the first deploy by design |
| Review findings | 20 raised (3 HIGH, 15 MEDIUM, 2 LOW) · **18 fixed** · 2 LOW open |
| Delivery-integrity findings | 1 HIGH (the build-breaking policy test) + 4 MEDIUM/LOW — **all addressed** |
| Health at close | **9.8 / 10** (Lightweight: test 10.0, findings 9.4, git hygiene 10.0) |

## Known Issues

1. **REQ-101 criterion 2 — the ARM64 build — is unproven.** The course server builds it natively; this host
   is x86_64. Tracked as TASK-008; verified at the first deploy.
2. **Two LOW review findings remain open** — "every run enforces the floor" is only true of the default run
   and the image build (`--no-cov` bypasses it), and "20 tests" counted cases rather than risks.
3. **`/recipes/{id}/edit` is the one route outside the visual matrix**, and `GET /new` is exercised only by
   the browser suite, so pytest's coverage number does not see it.
4. **The visual and container gates are manual.** Neither runs in CI; both are run before delivery and
   recorded as TCPs.
5. **The public demo is still writable and unauthenticated**, sample data only, by design.

## Sprint History

- **Sprint 1** — adopted baseline (card, stack, app, 16 tests).
- **Sprint 2** — demo data and container persistence; delivered v0.1.0.
- **Sprint 3** — goal: *"Close the two evidence gaps the card still carries — a measured coverage number,
  and automated checks for the visual claims."* Delivered 2/2 tasks, 3/3 points.
