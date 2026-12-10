---
gse:
  id: TCP-009
  type: test-campaign
  title: "pytest suite — TASK-006 (five LOW findings closed)"
  sprint: 4
  status: done
  created: "2026-12-10"
  author: agent
  traces:
    derives_from: [TASK-006]
    validates: [REQ-102, REQ-005, REQ-003]
---

# TCP-009 — canonical run for TASK-006

```
$ uv run pytest -q
TOTAL               240     22    91%
30 passed, 1 skipped in 4.96s
```

**When:** 2026-12-10T15:45:00Z · branch `gse/sprint-04/feat/low-findings` · Python 3.12.16

## What changed since TCP-007 (27 passed, 90.39 %)

| Test | Proves |
|---|---|
| **TST-034** | every `### TST-NNN` declared in a strategy is findable under `tests/` — 17 ids found; TST-033 exempted because this sprint declares it `planned` |
| **TST-035** | the half-emptied demo boundary: seed a DB, delete one sample, re-seed → still 2 rows, deleted one stays absent |
| **TST-036** | an invalid demo fixture fails loudly at seed time (`title_required`), leaving the table empty |

`app/validation.py` now holds `clean_recipe`, shared by the form and the seed (RVW-017) — the seed validates before
writing, so it is no longer a second unvalidated path.

## The 1 skipped

`tests/visual/test_layout.py` is reported as *skipped*, not *deselected*, in this worktree: `pytest.importorskip`
runs at collection, before `-m 'not visual'` filters. In the main checkout — whose venv has the `visual` group
installed — the same command reports "68 deselected". Same suite, two different words, depending on whether
Playwright happens to be installed.

**Reclassified after review (RVW-069): not cosmetic.** Module-level `pytest.importorskip` collapses all 68
visual cases into a single "1 skipped", and that is the configuration the image build uses. If the `visual`
group ever disappears from a developer checkout, 68 checks for REQ-002 c4 vanish and the count still reads
"1 skipped". Deferred with TASK-006's scope, recorded here so it is not prose.
