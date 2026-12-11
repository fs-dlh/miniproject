---
gse:
  id: INT-002
  type: intent
  sprint: 6
  status: draft
  created: "2026-12-11"
  traces:
    derives_from: [INT-001]
    decided_by: []
---

# End-user requests — intake for sprint 6

Captured verbatim on 2026-12-11, before any formalisation. This is the input to `/gse:reqs`; it is **not** a set
of requirements yet. Each request below is restated, checked against what the app already does, and given draft
acceptance criteria, a size, and the decision it needs.

Being blunt up front: **one of the four already works**, and **one is a data-model migration, not a feature**.

## The requests, verbatim

1. search by ingredient
2. search similar recipes including other languages
3. app proposes recipe for selected ingredients
4. cost calculation for the recipe

---

## 1 — "Search by ingredient"

**What exists today.** Search already matches ingredients. `list_recipes` runs `instr(search_text, …)` and
`search_text` is the folded **title + ingredients** (`app/db.py:74-85`). `REQ-002` criterion 2 says exactly this:
*"Given a term that appears only in an ingredient, when she searches it, then the recipe is found"* — and
`TST-008` covers it. Typing `bulgur` today finds the recipe whose title never mentions it.

**So what is actually being asked?** One of these — and they are different features:

| Reading | Effort | What it means |
|---|---|---|
| **A.** "find recipes containing this ingredient" — as opposed to matching the title | 1 pt | an ingredient-only filter, so a search for `pancakes` does not also return a recipe whose *ingredient line* mentions pancakes |
| **B.** "find recipes containing **all** of these ingredients" | 2 pts | several terms, AND semantics (`chicken` + `lemon` → only recipes with both) |
| **C.** "the same, ignoring how the ingredient is written" | +1 pt | `eggs` / `egg` / `2 eggs` must match — this is normalisation, and it is the same work items 2–4 need |

**Draft acceptance criteria (reading A):**
1. Given a recipe titled "Pancakes" and another recipe with "pancakes" only in its steps, when she searches with the ingredient filter, then only recipes whose **ingredient list** contains the term are listed.
2. Given the filter on and no match, then the page says "No ingredient matches this search."
3. Given the filter off, then today's behaviour is unchanged (`REQ-002` c1–c3 still pass).

**Decision needed:** A, B, or C. **Recommendation:** C — it is the only reading that survives contact with the
next three requests.

---

## 2 — "Search similar recipes including other languages"

**Two requests in one sentence, and one of them is hard.**

**(a) "similar"** — similar by what? Shared ingredients is the only signal the data supports; there is no cuisine,
category or tag field (out of scope per the card). Similarity = proportion of shared ingredients.

**(b) "including other languages"** — this is the hard half, and it is not a search problem. Ingredients are
free text written in the recipe's own language: the demo set has `"200 g flour"` (English) and
`"4 onions\n40 g butter"` alongside `"200 g de farine"` would be French. `fold()` removes case and accents; it
does **not** translate. `flour` and `farine` share no character substring, so no amount of folding will match them.

**What cross-language similarity actually requires** — pick one, and each is a real decision:

| Option | Cost | Consequence |
|---|---|---|
| **A.** An ingredient vocabulary: canonical ingredient + aliases per language (`flour` = `farine` = `un`) | 3–4 pts + ongoing curation | Works offline, is testable, and unblocks items 3 and 4 as well |
| **B.** A translation call to an external service | 2 pts + network + a new runtime dependency | Contradicts the card ("runs at home, no cloud") and `REQ-101` c3 (pure-Python runtime) |
| **C.** Ship only same-language similarity now | 1–2 pts | Honest, small, and defers the decision |

**Draft acceptance criteria (option C, same language):**
1. Given two recipes sharing 2 of 4 ingredients, when she opens one, then the other is listed under "similar".
2. Given a recipe sharing nothing, then it is not listed.
3. Given the list, then it is ordered by how much is shared, then by title.

**Decision needed:** A, B or C. **Recommendation: C now, A as a separate decision.** Option B should be refused
explicitly — it breaks the product's own promise to run offline at home.

---

## 3 — "App proposes a recipe for selected ingredients"

Feasible offline and honest: match the selected ingredients against each recipe's ingredient list and show the
recipes that fit best. The quality lives entirely in the **normalisation** — whether `egg`, `eggs` and
`2 eggs` are one thing.

**Draft acceptance criteria:**
1. Given she selects `flour`, `milk`, `eggs`, then the Pancakes recipe is proposed with 3 of 3 ingredients matched.
2. Given she selects one ingredient shared by two recipes, then both are listed, the better match first.
3. Given she selects an ingredient no recipe uses, then the page says so and proposes nothing.
4. Given a recipe requiring ingredients she did not select, then it may still appear, marked with what is missing.

**Size:** 2 pts (matching + ranking + one page), **plus** the normalisation work from item 1C if it is not done
first. This is the best-value request of the four: no new data, no external service, and it is genuinely useful
in a kitchen.

---

## 4 — "Cost calculation for the recipe"

**This is the one that is not a feature — it is a data-model change.** Today an ingredient is a free-text line:

```
200 g flour
300 ml milk
2 eggs
1 pinch of salt
```

There is no quantity field, no unit field, no ingredient identity and no price. To compute a cost you need all
four, and to get them there are two roads:

| Road | What it costs | What it breaks |
|---|---|---|
| **A. Parse the free text** (`"200 g flour"` → 200, g, flour) | 2–3 pts, fragile | every recipe a human typed by hand becomes a parsing lottery; `1 pinch`, `2 slices of bread`, `some salt` have no reliable structure |
| **B. Structure the data**: ingredient rows `(recipe_id, name, quantity, unit)` | **3–5 pts**, plus a migration of the 3 demo recipes and every test that writes a recipe | `REQ-001`, `REQ-003`, the add/edit form, the seed fixture, and the tests that assert ingredient text |
| **C. Price per recipe, typed by hand** (no quantities) | 1 pt | not a calculation; a note |

And whoever chooses A or B still has to answer: **where do prices come from, in which currency, and how do they
stay current** on a machine with no internet? Options: a small editable price table (per ingredient, per unit,
one currency), maintained by the user — the only option consistent with the card.

**Draft acceptance criteria (road B, the defensible one):**
1. Given an ingredient with a known unit price, when a recipe costs are shown, then the total equals the sum of quantity × unit price, in one stated currency.
2. Given an ingredient with no price, then the recipe shows a subtotal plus "3 ingredients without a price", never a silently wrong total.
3. Given a price changes, then every affected recipe reflects it on the next view (no stored totals).
4. Given the existing three demo recipes, then the migration preserves their text exactly as displayed today.

**Decision needed:** A, B or C — and the price source. **Recommendation: B, in its own sprint, after a design
decision.** It is the largest item here and it touches the part of the app that is currently most stable.

---

## Recommended sequencing

Sprint 6's budget is 3 points. The four requests do not fit in one sprint, and pretending otherwise is how the
last sprint's 2-point task produced 28 findings.

| Sprint | Work | Points | Why |
|---|---|---|---|
| **6** | **#3 propose by ingredients + #1 reading C** (shared normalisation) | **3** | One enabler, two visible features, no new data, no external service |
| **7** | **#4 cost calculation** after a `--decision` on the data model and the price source | 3–5 | Needs a schema change; cannot share a sprint with anything else |
| **8** | **#2 similarity**, once the ingredient vocabulary exists (option A) | 2–3 | It is the vocabulary that makes cross-language work, not the matching |

**The enabler all four share:** a canonical ingredient with aliases. `egg`/`eggs`, `flour`/`farine`, `2 eggs` →
`egg ×2`. Building it once, in sprint 6, is what stops items 2, 3 and 4 from each inventing their own.

## Open questions (for the next activities)

- **OQ-002** — request 1: ingredient-only filter, multi-ingredient AND, or normalised matching? `resolves_in: REQS` · `impact: scope-shaping`
  - **status: resolved** · resolved_in: REQS · answered_by: user · confidence: Verified · answer: **normalised matching** (case-fold, strip a leading quantity and unit, singularise English plurals). Costs ~1 point on TASK-014 and is the enabler for TASK-015/016/017. Traces: DEC-021.
- **OQ-003** — request 2: same-language similarity now, or wait for the vocabulary? `resolves_in: REQS` · `impact: scope-shaping`
  - **status: resolved** · resolved_in: REQS · answered_by: user · confidence: Verified · answer: **same-language similarity now**; the cross-language half waits for the ingredient vocabulary (TASK-019, blocked on OQ-006). Traces: DEC-022.
- **OQ-004** — request 4: parse free text or restructure ingredients into rows? `resolves_in: DESIGN` · `impact: architectural`
- **OQ-005** — request 4: where do prices come from, and in which currency? `resolves_in: DESIGN` · `impact: architectural`
- **OQ-006** — is a canonical ingredient vocabulary with per-language aliases acceptable as a new data model? `resolves_in: DESIGN` · `impact: architectural`
