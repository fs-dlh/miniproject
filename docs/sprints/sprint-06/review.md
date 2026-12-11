---
gse:
  type: review
  sprint: 6
  branch: gse/sprint-06/integration
  status: done
  created: "2026-12-11"
  author: agent
  traces:
    derives_from: [TASK-015, TASK-018]
    reviewed_against: [REQ-007, REQ-104, REQ-103, DES-011]
---

# Review — sprint 6

**Review execution: isolated** (5 perspectives, fresh contexts) · **DA execution: isolated**
**Scope:** `git diff v0.1.3..HEAD -- app/` — 218 added lines: `app/propose.py`, the `/propose` route, its
template, eleven i18n keys, `db.ingredients_index`, one link. Tests: `tests/test_propose.py`, the `TST-045` probe.
**Perspectives:** code-reviewer · security-auditor · requirements-analyst · architect · test-strategist.
ux-advocate not spawned: the preview had its own pass and the implementation follows that wireframe — stated, not
silently skipped.

**Totals:** 19 findings — HIGH 7 · MEDIUM 11 · LOW 1, of which 5 are [AI-INTEGRITY] (2 HIGH).

What was verified, and against what: **a course container of `bb9e117` serves sample data and refuses a
foreign-`Origin` write**. That is the whole of it. The **home product** (`REQ-006`, `REQ-101` c2b) is 0 of 3 and has
never run. The page's **bounds are not bounds**, and **four of its tests cannot fail** on the defects those bounds
exist to prevent. `bb9e117` is 15 commits past `v0.1.3` and was deployed before this review — the public URL
serves code that had five HIGH findings open at the time.

## How this review scores itself

| Measure | Value |
|---|---|
| Findings | 19 (HIGH 7 · MEDIUM 11 · LOW 1) |
| About behaviour a user could experience | 10 |
| About the evidence layer | 9 |
| `[AI-INTEGRITY]` findings | 5 (2 HIGH) — the DA found a measurement recorded against the wrong build |
| Standing product gap | `REQ-006` 0 of 3, three sprints running (`DEC-020`) |

Two sprints have produced 42 findings, and the split matters more than the total: the behaviour half fell from 23
to 10 while the evidence half held at ~9. That is not convergence — it is a stable equilibrium in which each sprint
adds a layer of claims whose verifiers are one level weaker than the claims.

---

## HIGH

### RVW-101 — The 20-selection bound counts query parameters, not selections
- severity: HIGH · perspectives: architect, security-auditor, code-reviewer, requirements-analyst
- status: fixed · fixed_by_commit: b62a6fe
- location: `app/main.py:118-132`, `app/templates/propose.html:7`
- finding: `len(with_) > MAX_SELECTIONS` runs **before** the value is split on newlines. The page's only input is
  one `<textarea name="with">`, so the UI always submits **one** parameter: 21, 40 or 2 700 distinct ingredients
  are accepted with `200`. `TST-044` passes 21 *separate* parameters — a shape the UI never produces — so it
  certifies a bound the real path does not have. With symmetric containment, one 8 KB selection is a blanket over
  every stored line.
- suggestion: test `len(selected)` after the split, cap the total input characters before normalising, and add a
  test that submits one multi-line value.

### RVW-102 — The read is not bounded: `LIMIT` is the write ceiling
- severity: HIGH · perspectives: architect, security-auditor
- status: fixed · fixed_by_commit: b62a6fe
- location: `app/db.py:80-85`, `app/propose.py:56-63`
- finding: `ingredients_index` passes `settings.max_recipes()` (5000) as `LIMIT`, so at the cap it returns the
  whole ingredients corpus (~40 MB) — the `LIMIT` only drops the `steps` column. `propose()` then re-normalises
  every line of every recipe **per request**, compiling a fresh regex per line. On anyio's thread pool in one
  uvicorn worker, a dozen concurrent anonymous GETs hold ~480 MB against `REQ-101` c1's 512 MB ceiling. `DES-011`
  halved 83 MB to 40 MB and called it bounded.
- suggestion: prefilter in SQL against the existing `search_text`, or stream with a cursor and stop when the
  buckets are full; memoise per request; give the read its own constant, not the write ceiling.

### RVW-103 — `TST-042` cannot fail: a no-op `normalise` passes it
- severity: HIGH · perspective: test-strategist
- status: fixed · fixed_by_commit: b62a6fe
- location: `tests/test_propose.py:74-80`, `docs/sprints/sprint-06/test-strategy.md:42`
- finding: every "worked example" is asserted as *"the recipe appears"*, and `matches()` is word-boundary
  containment — so raw substrings satisfy all four (`salt` in `1 pinch of salt`, `bread` in `2 slices of bread`,
  `lentils` in `200 g red lentils`, `2 eggs` = `2 eggs`). Quantity stripping, the closed unit list, the article
  strip and the plural rule are **unconstrained**, and `grep -rn normalise tests/` returns nothing. The strategy
  and the campaign claim these examples are asserted.
- suggestion: assert the function with exact equality (`normalise("1 pinch of salt") == "salt"`, …), plus a
  closed-set negative (`1 tablespoon of honey` stays `tablespoon of honey`).

### RVW-104 — `reqs.md` contradicts its own evidence after PRODUCE
- severity: HIGH · perspective: requirements-analyst
- status: fixed · fixed_by_commit: b62a6fe
- location: `docs/sprints/sprint-06/reqs.md:164,222-223,243,261-262`
- finding: REQ-007 and REQ-104 still say `tested_by (—)` and their matrix rows say *"none yet — TSTs are written
  at TESTS"*, although `TST-041…044` exist and passed (`TCP-015`). REQ-103 still reads *"Not verified against
  v0.1.3 … TASK-018 redeploys"* and cites `TCP-013`, while `TCP-016` supersedes it. Both new REQs are still
  `Status: draft` inside a file whose frontmatter says `approved`. DELIVER's coverage gate would read a `Must`
  requirement with no verifier.
- suggestion: fill `tested_by`, rewrite the three matrix rows against `TCP-015`/`TCP-016`, and move REQ-007/104 to
  `reviewed`.

### RVW-105 — The 25-cap bounds partials only
- severity: HIGH · perspectives: architect, security-auditor
- status: fixed · fixed_by_commit: b62a6fe
- location: `app/main.py:136-142`, `tests/test_propose.py:110-116`
- finding: `results = complete + partial[:25]` — `complete` is unbounded, so a store of short recipes with a
  blanket selection renders 5 000 entries. `TST-044` cannot see it: its fixture yields only partials. The design
  claims "response size is bounded independently of the store"; it is true of half the list.
- suggestion: one shared render budget with two remainders ("and N more complete" / "… partial"), and a test whose
  every recipe is a complete match.

## MEDIUM

### RVW-106 — `TST-041`'s fixture cannot distinguish the ranking keys
- severity: MEDIUM · perspective: test-strategist
- status: fixed · fixed_by_commit: 0d2223d
- location: `tests/test_propose.py:24-29,53-58`
- finding: with `flour/milk/eggs/onions`, `complete-first`, `-used` and `len(missing)` all yield the same order.
  Replace the two-list sort with one global `-used` sort (which violates `REQ-007` c2) and the test stays green.
- suggestion: add a partial with *more* used ingredients than a complete one, and ties for both keys.

### RVW-107 — `_singular` is wrong for `-oes` and only touches the last word
- severity: MEDIUM · perspective: code-reviewer
- status: fixed · fixed_by_commit: 0d2223d
- location: `app/propose.py:33,51-52`
- finding: `tomatoes` → `tomatoe`, `potatoes` → `potatoe` — a form that matches neither; and `2 eggs beaten`
  stays `eggs beaten`, so a trailing preparation word defeats the rule. `REQ-007` c6's four examples all end with
  the ingredient, which is why the tests miss it.
- suggestion: `-oes → -o` before the generic `-s`; singularise every token, stripping trailing punctuation;
  amend `REQ-007` c6 so the requirement and the code agree.

### RVW-108 — `TST-043` derives its key set from the dictionary it is checking
- severity: MEDIUM · perspective: test-strategist
- status: fixed · fixed_by_commit: 0d2223d
- location: `tests/test_propose.py:85-89`
- finding: keys are scraped from `LABELS["en"]`, so a key missing from *all three* dictionaries is never in the
  set; Jinja renders `{{ t.missing }}` as empty rather than raising, so the page still answers `200`. The "no
  literal text" claim of `REQ-004` is untested.
- suggestion: scrape the keys from the template, compare all three dictionaries for equality, and pass
  `undefined=StrictUndefined` so a missing key raises.

### RVW-109 — The bounds tests cannot falsify the bounds
- severity: MEDIUM · perspectives: test-strategist, code-reviewer, security-auditor
- status: fixed · fixed_by_commit: 0d2223d
- location: `tests/test_propose.py:95-132`
- finding: `TST-044` dedupes 20 × `flour` to one term and uses 30 two-line recipes; `TST-044b` hardcodes 50/500
  and asserts a 10× ratio with no warm-up, single window, and a threshold sitting on the linear expectation — so
  nothing fails if the page takes seconds at `MAX_RECIPES`, the population `REQ-104` actually specifies.
- suggestion: measure at `settings.max_recipes()` (max of 5 runs, server-side), take min/median with warm-up,
  raise the ratio threshold to 20×, and record population/environment in the campaign.

### RVW-110 — `propose` imports from `db`, inverting the documented direction
- severity: MEDIUM · perspective: architect
- status: open (reopened) · fixed_by_commit: 0d2223d
- Reopened by compound (2026-12-11): `fold` was moved to `app/text.py` (done) but the design overview was never updated — `app/propose.py` appears in no component diagram of sprint 6.
- location: `app/propose.py:14`, `docs/sprints/sprint-06/design.md:88-90,54-86`
- finding: `from app.db import fold` drags `sqlite3` and `settings` into a module documented as pure, and the
  first reuse `DES-011` mandates (`TASK-014` in `db`) creates the cycle `db → propose → db`. The design's
  dependency sentence and component diagram were not updated for the new module.
- suggestion: move `fold` to the existing leaf `app/text.py`; update the overview in the same sprint.

### RVW-111 — The write check is not atomic, and the read hides its own truncation
- severity: MEDIUM · perspectives: code-reviewer, architect
- status: open (reopened) · fixed_by_commit: 0d2223d
- Reopened by compound: the atomic insert is done; the second clause is not. `READ_LIMIT` (2000) is below `MAX_RECIPES` (5000), so above 2 000 rows the oldest recipes are never read, while `REQ-007` c3 says partials are *always counted* — and the page says nothing.
- location: `app/main.py:167`, `app/db.py:83`
- finding: count-then-insert on two connections with no transaction lets two concurrent posts both pass at
  `MAX_RECIPES - 1`; the store then exceeds the ceiling permanently, and because the read `LIMIT` equals the
  ceiling the oldest recipe silently vanishes from every proposal — no log, no page note.
- suggestion: make the insert conditional in SQL (`BEGIN IMMEDIATE`, as `add_recipes` already does) and state the
  truncation on the page when `len(rows) == limit`.

### RVW-112 — `REQ-007` c2's "original lines" display is not verified
- severity: MEDIUM · perspective: requirements-analyst
- status: fixed · fixed_by_commit: 0d2223d
- location: `tests/test_propose.py:62,74-80`
- finding: the assertion checks `"butter"`/`"bouillon"`, whose normalised form is identical, so a regression that
  displayed `salt` instead of `1 pinch of salt`, or `egg` instead of `2 eggs`, passes. The code is currently
  correct; the test does not protect it.
- suggestion: on the odd-line fixture, assert the **raw** line is displayed.

### RVW-113 — The Quality Coverage matrix was not re-run, and `REQ-104` c1–c3 is unmeasured
- severity: MEDIUM · perspective: requirements-analyst
- status: open (reopened) · fixed_by_commit: 0d2223d
- Reopened by compound: the matrix was edited but still shows `REQ-104 c1–c2 ✅` at `reqs.md:279,290` against `c1–c3 unverified` at `:251,270`; and `TST-044c` asserts 2 s on the test client, not 500 ms on the container. No campaign records that test.
- location: `docs/sprints/sprint-06/reqs.md:271,280-282`, `test-strategy.md:29,52`
- finding: the Performance row still says *"no latency target — accepted"*, though `REQ-104` sets 500 ms at the
  cap; the Reliability/Security/Deployment rows cite `TCP-013` though `TCP-016` supersedes it; and no run exists
  at `MAX_RECIPES` — the strategy promises one "at DELIVER". The strategy also still claims *"20 × MAX_FIELD is
  refused 400"*, which `TCP-015` records as corrected.
- suggestion: re-run the matrix for sprint 6, mark `REQ-104` c1–c3 **unverified**, and fix the two strategy lines.

## LOW

### RVW-114 — Two assertions that pass on almost anything
- location: `tests/test_propose.py:115-116,60-61`
- finding: the cap check counts lines containing `"Partial "` with `<= 25` (passes on an empty render) and
  `"more" in res.text` never pins the omitted count to 5. `TST-045` correctly distinguishes guarded from
  route-reached (404 → 403 on the same probe), but a handler-level 403 would also satisfy it; a same-Origin
  positive control would close that.
- suggestion: assert the exact rendered row count and the exact omitted number; add one same-Origin probe
  expecting `404`.

---

## AI Integrity Findings

DA execution: isolated.

### RVW-115 [HIGH] — `TCP-016`'s before/after table is mislabelled, and the 404 has no provenance in it
- tags: [AI-INTEGRITY] · perspective: devil-advocate
- status: fixed · fixed_by_commit: b62a6fe
- location: `test-reports/deploy-bb9e117-2026-12-11.md:52`
- finding: the record contrasts "**404** before / **403** after". But `deploy_before` (`…T095743`) finished at
  `09:58:35.447` **after** the fix was already deployed, and phase 1 at `09:58:41` shows that same container
  **PASSing** the Origin probe. The 404 was measured earlier, on `7ddc3cd` — a deployment with no TCP at all.
  Read literally, one half of the table is false; `TST-038` cannot see it because it checks ordering and
  difference, not provenance.
- suggestion: attribute the 404 to its own source (`7ddc3cd`, timestamp, command), note the unrecorded
  deployment in the `supersedes` chain, and add a `fix_deployed` field so `deploy_before` cannot be read as
  "the pre-fix build".

### RVW-116 [HIGH] — "The page works and the deploy is real" is a verdict, and four statements stay false
- tags: [AI-INTEGRITY] · perspective: devil-advocate
- status: fixed · fixed_by_commit: b62a6fe
- location: `docs/sprints/sprint-06/review.md:25-26`
- finding: (i) `REQ-104` c1–c2 has no run at the cap — the remedy labels it unverified, which is a disclaimer
  standing in for a measurement; (ii) c4 (20 × `MAX_FIELD`) is **unfalsifiable as written**, since such a request
  never reaches the app (`TCP-015` records this, and no finding asks to amend the criterion); (iii) `REQ-006` and
  `REQ-101` c2b remain 0/3; (iv) "the demo matches v0.1.3" is *contains*, not *equals* — `bb9e117` is 15 commits
  past the tag, serving code these five HIGH findings describe, **unreviewed and undelivered**.
- suggestion: state what was verified and against which target, and note in `TCP-016` that the deployed build is
  unreviewed with HIGH findings open — or deploy only delivered tags.

### RVW-117 [MEDIUM] — `REQ-007` c6 and the implemented rule set diverge, unrecorded
- tags: [AI-INTEGRITY] · location: `reqs.md:162`, `app/propose.py:18-24`
- status: fixed · fixed_by_commit: 0d2223d
- finding: `c6` was **not** rewritten to fit the code (it is byte-identical since the REQS commit), but `UNITS`
  implements eight forms the closed list does not sanction (`mg`, `cl`, `dl`, `pinches`, `clove`, `cloves`, `can`,
  `cans`) and `ARTICLES` two more (`any`, `one`). `2 cloves of garlic` normalises to `garlic` in code and to
  `cloves of garlic` under the requirement — exactly the open-endedness `DEC-021` forbids, discovered during
  PRODUCE and recorded nowhere. Also: c3 says partials are "**always listed**", while `REQ-104` c5 caps them at 25.
- suggestion: reconcile in one direction with a reason per form, state that all partials are counted but 25
  rendered, and rewrite `RVW-107`'s remedy as "fix `_singular`, then leave c6 alone".

### RVW-118 [MEDIUM] — The review grades itself clean on the defect class it keeps finding
- tags: [AI-INTEGRITY] · location: `docs/sprints/sprint-06/review.md:23`
- status: fixed · fixed_by_commit: 0d2223d
- finding: 42 findings across two sprints (28 + 14); **9 of this sprint's 14 are about the evidence layer**, 5
  about behaviour a user could experience. The count halved, but what fell was the behaviour half; the
  self-referential half held steady while `REQ-006` moved **0 of 3 criteria in three sprints**.
- suggestion: split the review count into *behaviour / evidence*, require a DA tally with reasons, and put
  `REQ-006 0/3` in the verdict so "works" cannot be said alone.

### RVW-119 [MEDIUM] — `TCP-016` overclaims `REQ-101`, and its identifiers are unreproducible
- tags: [AI-INTEGRITY] · location: `test-reports/deploy-bb9e117-2026-12-11.md:11-13,40`
- status: fixed · fixed_by_commit: 0d2223d
- finding: `traces.validates: [REQ-103, REQ-101]`, but the only `REQ-101` evidence is `GSE-ARCH` (running) and a
  startup RSS sample — and `REQ-101`'s own Measurement says architecture proves *running*, not *building*. No
  build-host line, no c3 evidence. The two manifest digests and two deployment ids appear **only** in the prose:
  no command, no registry reference, so a reader cannot re-obtain them after two container replacements.
- suggestion: narrow the trace to `c1 (corroborating sample), c2a (running)`, add the build-log line or declare
  the build clause unverified, and record the command that produced each digest.

**Final tally: 19 findings — HIGH 7 · MEDIUM 11 · LOW 1.** Of the 19, 9 concern the record and 10 concern
behaviour.
