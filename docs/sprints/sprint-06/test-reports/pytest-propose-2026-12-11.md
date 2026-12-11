---
gse:
  id: TCP-015
  type: test-campaign
  title: "proposal page — TST-041…044 green"
  sprint: 6
  status: done
  created: "2026-12-11"
  author: agent
  traces:
    derives_from: [TASK-015]
    validates: [REQ-007, REQ-104, REQ-004]
---

# TCP-015 — the proposal page, and the four verifiers it had to satisfy

- **Command:** `uv run --frozen pytest -q --cov-fail-under=87`
- **Run:** `2026-12-11T09:56:46Z → 09:57:05Z` at `c15bcc4` + the working tree
- **Result:** **46 passed, 68 deselected, 0 failed** · coverage **91.40 %** (floor 87)
- **Levels:** integration (`TestClient`). The deploy level is `TCP-016`, with `TASK-018`.

## What the six tests prove

| TST | Verifies | Result |
|---|---|---|
| TST-041 | complete matches precede partials; the partial names what is missing | pass |
| TST-041b | a selection matching nothing prints the empty state and no recipe name | pass |
| TST-042 | the closed normalisation set on `1 pinch of salt`, `2 slices of bread`, `some salt`, `200 g red lentils`, and her typed `2 eggs` matching a stored `eggs` | pass |
| TST-043 | eleven `propose_*` keys exist in en, fr and tr, and the page renders under each | pass |
| TST-044 | 21 selections → `400`; a `MAX_FIELD + 1` selection → `400`; 20 selections accepted; ≤ 25 partials with the remainder stated | pass |
| TST-044b | the ratio gate: 500 recipes must not cost 10× per recipe what 50 cost | pass |

## Three test expectations were wrong, and were corrected before this run

Recorded because the alternative — bending the code to meet a mistaken test — would have shipped the mistakes:

1. **TST-041** selected `flour/milk/eggs` and then expected `Onion soup` in the results. The soup matches *nothing*
   in that selection, so its absence was correct; the test now also selects `onions`, which makes the soup a
   partial match and keeps the property (complete before partial) intact.
2. **TST-043** compared raw HTML with `What's in your kitchen?`; Jinja escapes the apostrophe as `&#39;`. The
   assertion now unescapes, as `tests/test_app.py` already does.
3. **TST-044** demanded `400` for 20 × `MAX_FIELD`. That is **inside** the design's limit — the refusals are for
   *more than* 20 selections and for *longer than* `MAX_FIELD`.

## A finding worth keeping

The design's "20 × 8192" worst case **cannot reach the application**: `httpx` refuses to build a 164 kB query
string, and uvicorn/Traefik cap the request line well below it. The bound still matters (a single 8193-byte
selection is refused), but `REQ-104` c4 should describe the request as bounded by *the server's* limits first.
Recorded here rather than silently weakened in the test.
