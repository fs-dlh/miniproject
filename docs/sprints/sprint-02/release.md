---
gse:
  type: release
  sprint: 2
  version: "0.1.0"
  tag: "v0.1.0"
  commit: "d8ba4f9"
  created: "2026-12-10"
  updated: "2026-12-10T11:15:00Z"
  traces:
    implements: [TASK-002, TASK-003]
---

# Release v0.1.0 — Sprint 2

## Overview

First delivered version of RecipeBox. Sprint 2 closed the two gaps that made the demo fragile: the course
database now opens with three sample recipes, and the delivered container was proven to keep its data
across a restart and a redeploy. Along the way the review found and fixed a search defect that broke every
Turkish title beginning with `İ`.

## What's New

### Features
- **Demo data** — `python -m seed` inserts Pancakes (en), Soupe à l'oignon (fr) and Mercimek çorbası (tr)
  into an empty `/data`, and does nothing on a second run. It refuses to run without `DATA_DIR` unless
  `--yes` is passed, so it cannot write into the home database by accident. (TASK-002, REQ-005)
- **Container verification** — `tests/e2e/container_check.sh` builds the image, seeds inside the container,
  restarts it, replaces it with a new container on the same `/data`, and proves with a negative control that
  the mount is what preserves the data. (TASK-003, REQ-003, REQ-101)

### Bug Fixes
- **Turkish capitals in search** — `İ` case-folds to `i` + a combining dot, so "içli", "İÇLİ" and "YEMEĞİ"
  matched nothing. Both sides are now normalised (`NFKD`, combining marks stripped), which also makes the
  search accent-insensitive (`é`, `ğ`, `ş`, `ç`). Existing rows are re-indexed on the next start.
  (RVW-002, REQ-002)

### Improvements
- One transaction for the whole seed: a failure leaves the table empty, so a re-run can still complete.
- `lang` attributes on foreign-language recipe text (WCAG 3.1.2).
- The three demo recipes now carry quantities and a duration per step.

## Quality Summary

| Metric | Value |
|---|---|
| Tests | **25 passing**, 0 failing (TCP-003) |
| Levels run | integration (pytest), e2e (container script) |
| Requirements with a test | **6/6** active REQs |
| Review findings | 21 raised · 16 fixed · **5 LOW open** · 0 HIGH, 0 MEDIUM |
| Delivery-integrity findings | 5 raised (3 HIGH) · **all fixed** |
| Health at close | **9.1 / 10** (Lightweight: test_pass_rate 10.0, review_findings 8.5, git_hygiene 8.7) |
| Container | built, healthy, **38.62 MiB** RSS against a 512 MB ceiling |
| Security | no secrets, parameterised SQL, no known dependency vulnerabilities |

## Known Issues

1. **ARM64 unverified.** The image was built and tested on x86_64. Dependencies are pure Python and the base
   image is multi-arch, but the first course deploy is the real ARM64 test. (REQ-101)
2. **Visual claims are manual.** 44 px tap targets and no horizontal scroll were verified with screenshots at
   360×640, 768×1024 and 1280×800 — there is no automated visual test.
3. **No coverage percentage.** `pytest-cov` is not installed; TASK-005 in the pool exists for it.
4. **Five LOW review findings remain open** — seed bypasses `clean_recipe()`, TST-019's boundary, 16 carried
   TSTs without `TST-NNN` strings, the e2e's CWD/name coupling, and the unrecorded quality-checklist opt-out.
5. **The public demo is writable and unauthenticated.** Sample data only, by design; a visitor can delete a
   sample recipe, and re-seeding restores the set only when the table is completely empty (DEC-004).
6. **The e2e check is manual.** Nothing in CI runs it; it must be run before each delivery.

## Sprint History

- **Sprint 1** — adopted baseline (card, stack, app, 16 tests written before the state existed).
- **Sprint 2** — goal: *"Prove the two things the demo depends on: the three sample recipes exist before 0:00,
  and the container keeps its data across a redeploy."* Delivered 2/2 tasks, 3/3 budget points.
