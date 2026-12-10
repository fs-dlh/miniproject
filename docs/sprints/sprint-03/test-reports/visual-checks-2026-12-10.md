---
gse:
  id: TCP-005
  type: test-campaign
  title: "Visual layout checks in a real browser — 20 tests"
  sprint: 3
  status: done
  created: "2026-12-10"
  author: agent
  traces:
    derives_from: [TASK-007]
    validates: [REQ-002, REQ-004]
---

# TCP-005 — visual checks (TST-028…031)

**Command**

```
$ uv run --group visual pytest -m visual --no-cov -q
....................                                                     [100%]
20 passed, 25 deselected in 4.42s
```

**When:** 2026-12-10T12:20:00Z · Chromium headless shell 159 · branch `gse/sprint-03/test/visual-automation`

## What is now measured instead of asserted

| Claim (REQ-002 c4) | Before | Now |
|---|---|---|
| No horizontal scroll at 360×640, 768×1024, 1280×800 | three manual screenshots | 9 checks: `scrollWidth <= innerWidth + 1` on `/`, `/recipes/1`, `/new` |
| Tap targets ≥ 44×44 px | a string match on the stylesheet (`min-height: 44px`) | 9 checks measuring every visible `a, button, input, select, textarea` bounding box |
| Recipe readable on a phone | manual | title + ≥1 ingredient + ≥1 numbered step visible at 360×640 |
| Language switch keeps the recipe text | pytest on the HTML | browser test on the rendered page (REQ-004) |

## A real defect found on the first run

The tap-target test failed on all 9 page/viewport combinations with the same element:

```
'/' at 360x640: targets under 44px: [{'tag': 'a', 'text': 'RecipeBox', 'width': 95, 'height': 29}]
```

The header brand link was **95×29 px** — the only control in the app below 44 px, and it had survived two
sprints because the previous check asserted a CSS string, not a rendered box. Fixed in
`app/static/style.css`: `.brand` now uses `display: inline-flex; align-items: center; min-height: 44px`.

## How it is wired

- Playwright lives in its **own dependency group** (`visual`), so `uv sync` in the image build never
  installs it and the container stays at 205 MB. Tests are excluded from the default run by
  `-m "not visual"` and need `--no-cov` (a subset cannot meet the 60 % floor that guards the full suite).
- The harness starts a **real uvicorn process** on a free port with a throwaway `DATA_DIR` and the demo
  recipes seeded — no mocks, no TestClient.
- Browsers are installed once: `uv run --group visual playwright install chromium` (126 MB, cache).

## Limits

- One engine (Chromium). Safari/iOS WebKit is the device she actually holds; a WebKit run is not part of
  this campaign.
- No visual regression (pixel diff) — these are layout properties, not baselines.
- Not in CI: the image build has no browser. `tests/e2e/container_check.sh` and this suite are both manual
  before DELIVER.
