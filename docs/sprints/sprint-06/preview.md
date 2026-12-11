---
gse:
  type: preview
  sprint: 6
  branch: gse/sprint-06/integration
  status: approved
  created: "2026-12-11"
  traces:
    derives_from: [TASK-015, DES-011]
    implements: [REQ-007, REQ-104, REQ-004]
---

# Preview — sprint 6, TASK-015

## Preview Variant

**Static (wireframe + walkthrough).** The skill's default for a `web` domain is *scaffold-as-preview*, and I am
not taking it: this project is not a new app, so a scaffold would have to be the production page itself —
`PRODUCE` would then begin by validating already-written code, and there is no setup cost to recover. `TASK-015`
is one route and one template; the wireframe plus `REQ-007`'s ranking rules settle it faster than a half-built
page would.

## UI Previews

### TASK-015 — Propose recipes from what is in the kitchen

```
┌──────────────────────────────────────────────────────────────────────┐
│  RecipeBox                          English  Français  Türkçe        │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Qu'est-ce qu'il y a dans la cuisine ?                               │
│                                                                      │
│   ┌────────────────────────────────────────────────────────────┐     │
│   │ flour                                                      │     │
│   │ milk                                                       │     │
│   │ eggs                                                       │     │
│   └────────────────────────────────────────────────────────────┘     │
│                                    (un par ligne)                    │
│                                                                      │
│                         ┌──────────────────────────┐                 │
│                         │  Trouver des recettes     │                 │
│                         └──────────────────────────┘                 │
├──────────────────────────────────────────────────────────────────────┤
│  Compris : flour · milk · eggs                                       │
│                                                                      │
│  ✓  Pancakes — vous avez tout                                        │
│     flour · milk · eggs                                              │
│                                                                      │
│  ✓  Crêpes — vous avez tout                                          │
│     flour · milk                                                     │
│                                                                      │
│  ◐  Soupe à l'oignon — il manque 2 : beurre · bouillon               │
│                                                                      │
│  … et 3 autres recettes partielles                                   │
└──────────────────────────────────────────────────────────────────────┘
```

**Interaction — one field, one submit.** A textarea, *one ingredient per line*, exactly the convention the add
form already uses (`form.html`). This replaces the first draft's pill-and-add loop, which could not work without
JavaScript: with no sessions and no script, every "add" would have been a full page load that also ran the search,
and three ingredients would have cost three reloads, three keyboard dismissals on a phone, and two indistinguishable
buttons. One textarea, one submit, one result — and correction is editing text she can see.

The server splits on newlines, trims blanks, drops duplicates **after normalisation** (`REQ-007` c6), and answers
`GET /propose?with=…`. **"Compris :"** repeats what it understood, so a typo or an accent that normalised away is
visible before she reads the results.

**Results carry the fact in words, not in a fraction.** `✓ Pancakes — vous avez tout` and
`◐ Soupe à l'oignon — il manque 2 : beurre · bouillon`. The glyph and the colour are decoration behind the
sentence (`aria-hidden="true"`); a screen reader announces *"Pancakes, you have everything"* and *"Soupe à
l'oignon, missing 2: beurre, bouillon"*. The first draft's `3 / 3` and `2 / 4` are gone — they were a score the
design claimed never to show, ambiguous at a glance, and three encodings of one fact.

**Empty states**, one line each, the textarea still there:

| Situation | Text |
|---|---|
| nothing selected | Ajoutez ce que vous avez sous la main. |
| nothing matches | Rien ne correspond encore. Essayez avec moins d'ingrédients. |
| the box has no recipes | Il n'y a pas encore de recettes. Ajoutez-en une d'abord. *(link to the add form)* |

**The 25-match cap** is a line, not a control: `… et 3 autres recettes partielles` — and at one it reads
`et 1 autre`. The omitted rows are the bottom of a total order, so nothing she could cook is hidden.

**Getting there.** `TASK-015` is one route and one template, so without a link the page would be reachable only by
typing the URL. One line is added to `index.html` beside the existing Add link:

```html
<p><a class="button" href="/propose">{{ t.propose_link }}</a></p>
```

The brand in the header is the way back — the same path every page already offers.

**Access and layout.** Single column below 768 px; the textarea and the one button are ≥ 44 × 44 px with a visible
focus ring (`.button`, `style.css`); results are a real `<ul>`, so the count and the sentence are announced in
order; no state is carried in colour alone.

## Interface text — all three languages, keys only

No literal text in the template; every string comes from `LABELS`, as on every other page (`REQ-004`, Must).

| Key | en | fr | tr |
|---|---|---|---|
| `propose_link` | Propose | Proposer | Öner |
| `propose_title` | What's in your kitchen? | Qu'est-ce qu'il y a dans la cuisine ? | Mutfağında ne var? |
| `propose_hint` | one per line | un par ligne | her satıra bir tane |
| `propose_find` | Find recipes | Trouver des recettes | Tarif bul |
| `propose_understood` | Understood | Compris | Anlaşılan |
| `propose_have_all` | you have everything | vous avez tout | her şeyiniz var |
| `propose_missing` | missing {n}: | il manque {n} : | eksik {n}: |
| `propose_more` | and {n} more | et {n} de plus | {n} tane daha |
| `propose_empty` | Add what you have. | Ajoutez ce que vous avez sous la main. | Elinizdekileri ekleyin. |
| `propose_no_match` | Nothing matches yet. Try fewer ingredients. | Rien ne correspond encore. Essayez avec moins d'ingrédients. | Henüz eşleşme yok. Daha az malzemeyle deneyin. |
| `propose_no_recipes` | No recipes yet. Add one first. | Il n'y a pas encore de recettes. Ajoutez-en une d'abord. | Henüz tarif yok. Önce bir tane ekleyin. |

## Feature Walkthroughs

*As the cook, at home, with a phone in one hand and the fridge door open.*

1. She taps **Proposer** on the recipes page and types the three things she sees, one per line.
2. **Compris :** shows flour, milk, eggs — she can see the page read her right.
3. Pancakes first, complete — she can cook it now. Crêpes next, also complete: between two complete matches the
   shorter ingredient list wins, so a two-ingredient recipe outranks a five-ingredient one she could also make.
4. Soupe below, partial, with **beurre** and **bouillon** named — that line is the whole point: it tells her what
   one shopping trip would add.
5. If nothing matches, she edits the textarea and resubmits; her text is still there.

**Deliberately not shown:** prices (`TASK-016`), cross-language matching (`TASK-019`), and "similar recipes"
(`TASK-017`). Each is a separate decision and its own preview.

## Inform-tier Decisions

Made while producing this preview; offered for acceptance at closure.

- **A textarea, not pills.** The pill-and-add loop needed JavaScript the app does not have; the textarea is the
  form convention already in use, and one submit replaces a reload per ingredient.
- **Words carry the result, glyphs decorate.** `vous avez tout` / `il manque 2 : …` instead of a fraction; the
  `✓`/`◐` are `aria-hidden`.
- **The cap line, not pagination.** `et N de plus` with correct singular; a shortlist is what she asked for.
- **One link on the recipes page.** Small scope addition to `index.html`, recorded here rather than discovered at
  the demo.
