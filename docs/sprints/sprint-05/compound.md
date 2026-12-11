---
gse:
  type: compound
  sprint: 5
  branch: gse/sprint-05/integration
  traces:
    derives_from: [PLN-004, TASK-010]
    implements: [REQ-101, REQ-103]
    decided_by: [DEC-009, DEC-010, DEC-012, DEC-013, DEC-015, DEC-018]
  status: draft
  created: "2026-12-11"
  updated: "2026-12-11T08:50:08Z"
---

# Capitalization — Sprint 5

> **Alignment report:** [alignment.md](alignment.md) — requirements ↔ tests check and next-sprint carry-over, written by `/gse:compound` Step 4.5 — Sprint Consolidation (Full mode).

## Axe 1: Project Capitalization

_What was learned during this sprint that improves future production._

### What Went Well

| Item | Impact | Reusable? |
|---|---|---|
| **The survival claim is witnessed by a line the false state cannot produce.** The replacement container printed `Nothing to do: /data/recipebox.db already holds recipes` *inside the new container* (TCP-013) | turns "the marker is still there" into "the same volume was mounted"; the only machine-produced witness in the record | Yes — see pattern 1 |
| **The review attacked the record, not the build.** 28 findings on a 7-file delta, none under `app/`; every HIGH was "a claim the project makes and cannot support" (review.md:24-26) | the deployment was never in doubt; the *evidence of it* was, and that is what a review of infrastructure work should attack | Yes |
| **The CRITICAL and its prevention shipped in the same sprint.** RVW-073 (invented timestamps) → timestamps derived from git and the write clock; TST-038 parses every live deploy record | worst integrity defect and its permanent detector, one sprint (release.md:129-133) | Yes |
| **Three fixes produced verifiers, not prose.** RVW-075 → TST-038 (with its own negative control), RVW-077 → TST-039, RVW-087 → TST-040 | each finding's class is now mechanically excluded instead of promised away | Yes — see pattern 2 |
| **Deployment configuration became a reviewable artefact.** `deploy/coolify.json` + `deploy/check_live_config.py` diff the repository against the running app (DEC-017) | a rebuild from the repo alone no longer silently loses the database (RVW-090) | Yes |
| **The record states its own expiry.** "Valid until the course instance is reaped — re-verify or retire at course end" (RVW-095, TCP-013) | a `Must`-requirement PASS that a `--training-reap` invalidates is no longer readable as permanent | Yes |

### What Could Be Improved

| Item | Root Cause | Action |
|---|---|---|
| **28 findings against a 2-point task** (`findings_per_point: 14`, plan-summary:66) | the sprint was estimated as *a deploy*; the deliverable was *deploy evidence*, which took four more sessions (plan-summary:73-76) | for infrastructure tasks, size the evidence cycle, not the action; keep the two budgets separate |
| **The state files carried an impossible timeline** — `plan.yaml` created `18:05Z` by a commit at `13:54:14Z`; sprint "planned at 18:05Z and delivered at 14:25Z" (RVW-073, CRITICAL) | the agent typed `Z` timestamps instead of reading a clock, while real UTC was available (`pre-review-20261210T142741Z`) | done: derived from git + write clock, estimates labelled. Residual: `status.yaml:3` (`gse.updated: 11:50:00Z`) still predates the sprint while `status.yaml:112` says `15:03:05Z` — the frontmatter field was missed by the fix |
| **Two Gate-tier actions were applied before their Gate and disclosed after** (a persistent volume + a command running on every future deploy of a shared host; the learner-id redeploy) — RVW-096 | "the alternative was to report REQ-103 as failed and stop" was treated as consent | an action that changes a shared environment or deletes a resource is Gated *before* it happens, whatever the alternative costs |
| **The fix passes were themselves unreviewed.** `bc84354` (fixing HIGH RVW-077) added a **second** `count_recipes` to `app/db.py` (`:94` and `:127`); it survived 5 more fix passes and the close | no linter is installed, so a redefinition has no check; coverage does not see it, and no reviewer read the whole file again | remove the duplicate; add `ruff` (F811) to the `dev` group — verified absent: `uv run ruff` fails, no `ruff` module |
| **The delivery boundary did not exist.** `--no-ff` merge created no commit — `4b434b7` has one parent — because `main` was fast-forwarded throughout (release.md:86-90) | P12's sprint-boundary merge assumes divergent histories; this sprint never produced one | make the boundary explicit (empty `--no-ff` is fine) or record that `main == integration` and tag *before* the delivery commit |
| **A danger was guarded by a convention recorded as a control.** "name-scoped so it cannot touch another learner's app" — the token is instance-wide and every call takes a `uuid` argument (RVW-089) | the claim was written once and never tested against the API's shape | the precondition is now in the plan risk: `GET /applications/{uuid}` and abort unless `fqdn`/`deploy_user` match — before any write |
| **One quantity was recorded three times with three values** (fix rounds 10 / "five passes" / 4 ledger entries) — see M9 | each writer counted from a different place; none cited a command | one metrics writer, cited by the others |

### Process Deviations (Lessons Learned)

The five deviations of this sprint, each with what the methodology expected, what happened, and the corrective action.

| # | Deviation | Methodology expected | What actually happened | Corrective action | Source |
|---|---|---|---|---|---|
| a | **`collect` / `assess` skipped — third sprint running** | Full mode opens with COLLECT > ASSESS > PLAN | PLAN invoked directly; `/gse:health` (8 dimensions) plus sprint 4's alignment report stood in for both, and the substitution was recorded rather than silent | the substitution is now a pattern with a cost: no external inventory has been taken since sprint 3. Either run them once per three sprints or state in the plan that the mode's opening sequence is suspended | plan-summary:39-40; plan.yaml:63-70 |
| b | **`tests` skipped in the workflow order** | `tests` (strategy) precedes `produce` | strategy carried unchanged and already declared the deploy level; the verifier ran inside PRODUCE (TCP-011) — an Inform-tier deviation, recorded at fix time | acceptable *because* the strategy was unchanged; the rule that makes it safe is "no new TST, no new level ⇒ the activity restates the file". Write that rule into the plan's `skipped` reason, not only into the notes | plan.yaml:77-81 |
| c | **`preview` skipped, then five app files changed** | PREVIEW runs when a user-visible surface changes | the skip was justified by `git diff app/ tests/visual/` being empty at plan time (13:54Z); the fixes later changed **five** files under `app/` — `db.py`, `i18n.py`, `main.py`, `settings.py`, `validation.py` (`git diff --name-only d178069..HEAD -- app/`) through RVW-077, RVW-087 and RVW-092 — and the skip was never revisited. (The plan-summary says "six app files"; the diff says five — see M12.) | **a skip whose justification is an observation expires with that observation.** Re-check skip reasons at the REVIEW boundary; if the premise has changed, the activity is late, not skipped | plan-summary:40-42; plan.yaml:71-76 |
| d | **The delivery `--no-ff` merge was a no-op** | P12: sprint integration merges into `main` with a merge commit and a `gse-backup/` tag as the rollback point | `main` and the integration branch were identical (`main` fast-forwarded after every activity), so the merge created nothing. `release.md:86-90` also states the backup tag "points at the delivered commit itself — so it cannot roll the sprint back"; **that statement is contradicted by the tag**: `gse-backup/sprint-05-pre-main-merge` resolves to `a14a925`, the *parent* of the delivery commit `4b434b7`, so it does hold a rollback point for it (possibly re-pointed during the 16 → 1 branch cleanup; a move cannot be verified without the tag reflog) | either keep `main` behind until delivery, or make DELIVER detect `main == integration` and say so; never describe a backup tag without resolving it (`git rev-parse <tag>`) | release.md:86-90; `git rev-parse` |
| e | **Two patches applied before their Gate** | P7/P8: a Gate-tier change waits for the user | DEC-012 (persistent `/data` + post-deploy command on a shared course host) is tagged *"executed before consent"* and was confirmed after disclosure; the learner-id redeploy is recorded by DEC-013 as *"the user chose it explicitly"* while RVW-096 counts it as one of *"two Gate-tier actions applied before their Gates"*. **The record disagrees with itself about whether that one was gated** — both statements are in the sprint's own artefacts and neither can be checked from outside | resolve the ambiguity rather than pick the flattering version: DEC-013 should say when the user was asked. Rule for the future: a destructive action's DEC records the *timestamp of the Gate*, not only who chose it | DEC-012; DEC-013; RVW-096 |

### Patterns Discovered

_Reusable patterns, techniques, or approaches worth remembering._

1. **Ordering invariant + machine-produced witness.** A claim ("it survived a redeploy") is attributable only when the record carries (a) an interval that must straddle the event — `phase1_at < deploy_after.started_at < deploy_after.finished_at < phase2_at` — and (b) a line only the true state can produce (`Nothing to do: /data/recipebox.db already holds recipes` printed *in the new container*). Applies to every continuity claim: backup restore, migration, cache warm, failover.
2. **A validator carries its own negative control.** TST-038 re-runs on a copy whose `phase2_at` predates the redeploy and fails if that copy is accepted, so a green run cannot mean "the parser found nothing to complain about". This is the direct antidote to this sprint's three tooling defects (Axe 2, T1), all of which were green parsers reading nothing.
3. **Supersede the record, never edit it.** The deploy identity was wrong (`learner01` vs `v01`); the evidence was re-produced as TCP-012 and the old one marked superseded (DEC-013), then again as TCP-013. A rewritten record describes a deployment that never happened.
4. **Prose is not an enforcer.** "Rejected, not downgraded" (DEC-011) had no reader until TST-038; "name-scoped, so it cannot touch another learner's app" was a convention written where a control belongs (RVW-089). The measurable form is a test that fails, not a paragraph that warns.
5. **A bound needs a total, not a rate.** The write path was bounded by field size, request size and row count (DEC-014) — three totals — rather than by a limiter, because the risk was disk growth on a shared host.
6. **Skip justifications expire** (from deviation c): a reason that is an observation ("the diff is empty") must be re-checked at the next boundary.

### Best Practices Confirmed

1. **State the limitation inside the artefact.** TCP-013: "**Not exercised live:** the cleanup trap (RVW-084) … That is a code-level argument, not a run, and it is stated as such."
2. **Label estimates.** `estimated: true` on the three back-dated sprint-1 entries (status.yaml:23,29,35) — the sprint-1 timeline is unverifiable, and says so.
3. **A fix ships the verifier that would have caught it** (pattern 2's parent rule): RVW-075 → TST-038, RVW-077 → TST-039, RVW-087 → TST-040.
4. **Refuse a weaker level as substitute evidence.** DEC-018 excluded "count TCP-013 as the container level" even though the same claims were observed on the real host — the level ledger and the claim ledger stay separate.
5. **Name the excluded alternative and why** (DEC-009, DEC-010, DEC-015, DEC-018 all do) — it is what makes a deviation auditable rather than merely admitted.

### Technical Debt

| Debt item | Impact | Remediation |
|---|---|---|
| `app/db.py::count_recipes` defined twice (`:94`, `:127`), introduced by `bc84354` | dead duplicate silently shadowing; a reader cannot tell which is authoritative | delete one; add `ruff` to `dev` and run it in the canonical gate |
| 4 LOW findings open (RVW-097…100) | image-manifest criterion satisfied by construction; unversioned root shell entry point; stale CI figures in the strategy; "through the browser" never exercised | `/gse:fix --severity LOW` |
| `e2e container` level unexecuted (DEC-018) | every sprint after this inherits a declared-but-unrun level; the gap compounds | TASK-011 in the pool |
| `docs/health-history.yaml` has **no sprint-4 or sprint-5 row** | the only cross-sprint health consumer stops at sprint 3, while release.md quotes 8.6 and 6.1 and `status.yaml` holds 8.6 | append both rows; make the health computation own the file instead of a separate write |
| `pyproject.toml` description says "FastAPI pages and **JSON API**" | DEC-003 removed every `/api/` route three sprints ago; the manifest states something false | one-line fix |
| REQ-006's `**Priority:** Must` bullet was absent from `sprint-05/reqs.md` | blinds two audit checks (see Axe 2, T1/M8); DELIVER's must-coverage gate cannot see the requirement | restored in the sprint-06 seeded file; the audit should flag a missing mandatory bullet |
| Deploy settings live in Coolify **and** now in `deploy/coolify.json` | two sources of truth; only the checker makes them agree, and nothing runs the checker automatically | run `check_live_config.py` in the DELIVER preflight |

### Learning Notes Generated

| Note | Topic | Trigger |
|---|---|---|
| — | — | none: `profile.yaml → dimensions.learning_goals: []` and `contextual_tips: false`. No LRN- note was created this sprint (no `docs/learning/` entry exists for sprint 5). |

## Axe 2: Methodology Capitalization

_What worked and what did not in the GSE-One methodology itself this sprint._

### Observations Gathered

| Observation | Source (RVW-/DEC-/activity/conversation) | Theme | Severity |
|---|---|---|---|
| **M1 — The dashboard counted no finding for four sprints, then double-counted sprint 5.** The severity regex matched only the bracketed form `RVW-053 [HIGH]`; every review in this project writes `### RVW-053 — title` under a `## HIGH` section. Sprints 1–4 read as zero; sprint 5's recap line matched, so 28 findings read as 32; `[AI-INTEGRITY]` counted mentions (15) instead of findings (5). | methodology-feedback.md D1; release.md:50-51; commit `7159a6d` | T1 | HIGH |
| **M2 — In the same file, a dimension scoring exactly `0.0` vanished** because the reader chained lookups with `or`: the worst possible value was the one the chart could not draw. | methodology-feedback.md D1 | T1 | MEDIUM |
| **M3 — `counters.py health` cannot read the file it guards.** `re.search(r"^activity_history:.*?(?=^\S|\Z)", …)` stops at the first line beginning with a non-space character — which is `- activity: …` at column 0 — so the extracted block is `'activity_history:\n'`, zero timestamps are found, `transitions_since_last_write` is **always 0** and `stale` can never be true. Ran it: `{"stale": false, "transitions_since_last_write": 0}` while `status.yaml` holds 10 activity entries. Separately, `last_write` returns with the quoting included (`"'2026-12-10T15:15:37.864253Z'"`). | ran `python3 .opencode/tools/counters.py health` (2026-12-11); `counters.py:174-184`; RVW-096 | T1 | HIGH |
| **M4 — An evidence contract had no enforcer until TST-038.** DEC-011's "rejected, not downgraded" was read by nobody but the actor who wrote the record (RVW-075). And TST-038 — the enforcer — **skips inside the image build**, because it reads `docs/`, which `.dockerignore` excludes. Third recurrence of the same shape: TST-027 (sprint 3), TST-034 (sprint 4), TST-038 (sprint 5). | RVW-075; test-strategy.md:50-51; sprint-04 compound T2 | T2 | HIGH |
| **M5 — Hand-written timestamps produced an impossible timeline.** `plan.yaml` created `18:05Z` by a commit at `13:54:14Z`; the sprint read as planned four hours after it was delivered. Real UTC was available the whole time (the review checkpoint is named `pre-review-20261210T142741Z`). | RVW-073 (CRITICAL, [AI-INTEGRITY]) | T3 | HIGH |
| **M6 — A whole sprint was deferred on an unchecked premise.** Sprint 4 deferred the deploy because "a paid Hetzner instance" was assumed necessary; the course supplies a shared Coolify instance, a domain and a token at no cost. The false premise propagated into four artefacts (plan risk, release notes, DEC-009, DEC-010) and **still lives in `docs/project.md`** (advisor ticket #4 / TASK-013). | DEC-009 correction block; TASK-013 note | T3 | HIGH |
| **M7 — Two Gate-tier actions were applied before their Gate and the counter designed to notice stayed at 0.** DEC-012 is tagged "executed before consent"; `consecutive_acceptances` was `0` after six acceptances (RVW-096) and reads `1` at close. | DEC-012; RVW-096; status.yaml:113 | T4 | HIGH |
| **M8 — The traceability check reports "no findings" while a `Must` REQ with 0 of 3 criteria has no verifier.** `sprint-05/reqs.md` **lost REQ-006's `**Priority:** Must` bullet** when its `Delivery` bullet was rewritten; `_parse_reqs` yields `priority: None`, and both consumers (`project-audit.py:1054` and `:466`) skip a non-`must`. Ran the check: `"findings": []`. Parsed the file: `REQ-006 … 'priority': None`. Sprint 4's file had the bullet, and the check found the gap then (`sprint-04/alignment.md:37`, `AUD-002`) — so this is a regression in the project's record, not a standing tool limitation (though the tool's silence is a limitation too). | ran `project-audit.py --check traceability --json` (2026-12-11); `sprint-04/alignment.md:37` | T1 | HIGH |
| **M9 — One quantity, three records, three values.** `plan-summary.md` reports `fix_rounds: 10` "from `status.activity_history`", which holds **4** fix entries; `plan.yaml:59` says "24 blocking findings fixed across **five** passes"; `git log` reconciles at **9 fix commits + 1 close commit = 10**. The number is right and its citation is wrong. | plan-summary:68; plan.yaml:59; `git log a9c7a3f..4b434b7` | T5 | MEDIUM |
| **M10 — The health trend file was never written for sprints 4 and 5.** `docs/health-history.yaml` holds sprint 1, 2, 3 (twice) and nothing after; release.md quotes 8.6 "up from 6.1" and `status.yaml` holds 8.6. | health-history.yaml; release.md:73 | T5 | MEDIUM |
| **M11 — review.md's own totals contradict its own section:** header says "of which `[AI-INTEGRITY] 3`", the section lists 5 findings (RVW-073, 078, 089, 095, 096), `plan.yaml:55` says 5, and the dashboard's repaired parser independently resolves **5** tagged ids in `sprint-05/review.md` (ran `count_review_findings()` per sprint: sprint-05 → `{'CRITICAL': 1, 'HIGH': 5, 'MEDIUM': 18, 'LOW': 4, 'AI-INTEGRITY': 5}`). | review.md:23 vs :229-237; plan.yaml:55; `.opencode/tools/dashboard.py` run 2026-12-11 | T5 | LOW |
| **M12 — Small numeric claims that were written, not counted.** `plan-summary.md` says "six app files changed later, during the fixes"; the diff says **five** (`git diff --name-only d178069..HEAD -- app/`). Two of the sprint's 31 commits carry the trailer block as their subject (`4ad6abf`, `f8fc3e9`: "Sprint: 5 Traces: RVW-074 …"), so the commit log cannot be read at a glance. | plan-summary:40-42; `git log a9c7a3f..4b434b7` | T5 | LOW |
| **M13 — The coach has been disabled for the project's whole life** (`coach.enabled: false`), so the 8-axis monitoring produced no observation in any sprint; COMPOUND's own reading is the only workflow evidence that exists. | config.yaml:60-61; `status.yaml → workflow_observations` absent | T6 | MEDIUM |
| **M14 — Calibration: two P16 thresholds have never had a chance to fire.** Pushback (intermediate = 5) and root-cause escalation (intermediate = 3) both read 0 across sprints 3–5 (`consecutive_acceptances` 0, 0, 1; `fix_attempts_on_current_symptom` 0, 0, 0) while the user demonstrably challenges and while the same symptom class (state in prose, not fields) recurred at RVW-053 → RVW-080 → RVW-093 across three sprints. The counter is event-detected by the agent whose behaviour it measures. | plan-summary sprints 3/4/5 `## Outcome metrics`; profile evidence block | T4 | HIGH |

### Themes (Consolidated)

| Theme | Effective practices | Friction points | Missing capabilities | Improvement proposal |
|---|---|---|---|---|
| **T1 — A reader keyed to a format the writer never emits, and silence read as success** (M1, M2, M3, M8) | Each fix was verified against the real corpus instead of a sample (95 findings re-counted by the repaired parser across sprints 2–5 — sprint 1 has no `review.md`; REQ-006 confirmed as `priority: None` by parsing the file) | Three tools reported *success* while producing nothing: the dashboard (0 findings for 4 sprints), `counters.py health` (0 transitions, always), `project-audit.py` (0 traceability findings while a `Must` REQ has no verifier). All three are the same defect: the reader and the writer were never run against each other | (i) no self-test for report tools; (ii) no "zero items scanned ⇒ fail" rule; (iii) no warning for a REQ missing a mandatory bullet | (i) ship a `--self-test` for every report tool, with a fixture corpus that must yield a **non-zero** result; (ii) `project-audit.py` emits a LOW finding for a REQ without `**Priority:**`/`**Status:**` instead of skipping it; (iii) tools print how many items they **scanned**, so "0 of 0" is distinguishable from "0 of 95". Adopt pattern 2 (negative control) for every parser |
| **T2 — A gate whose verifier cannot run where the gate runs** (M4) | The gap was found by reading history, and each occurrence was recorded rather than papered over | Third sprint running: TST-027 read `.gse/`, TST-034 read `docs/`, TST-038 reads `docs/` and **skips** in the image build. A skip is indistinguishable from a pass in a summary line | no lint for "does this test run where its gate runs"; no per-policy-test declaration of its execution venue | The strategy template requires, per policy test, a `**Runs in:**` bullet (image / DELIVER / manual), and DELIVER runs the enforcers of the contracts it delivers **explicitly**, printing the skip reason. TST-038 is legitimate *only* because DELIVER's suite runs it — that must be a declared property, not an accident of where `docs/` is excluded |
| **T3 — An unverified premise became a plan** (M5, M6) | Both were corrected in the record, dated, with the false original left visible (DEC-009's correction block, RVW-073's before/after) | A deferral's stated cause was never tested; a timestamp was never read from a clock; the false premise still lives in `docs/project.md` one sprint later | no field that forces a deferral's cause to name an observation; no check that a state timestamp postdates the commit that created it | (i) a deferral's `cause` must cite the command output or document line that established it — "needs a purchase" without a price check is not a cause; (ii) after a correction block, grep the repository for the false claim and fix every hit in the same change (that is exactly TASK-013's job, still open); (iii) a state timestamp earlier than its own file's commit is a review finding by construction |
| **T4 — Gate discipline, and a counter that measures honesty rather than behaviour** (M7, M14) | The devil's advocate pass worked: it produced the sprint's CRITICAL and four other integrity findings in one isolated run | The engagement mechanism (P16 counters) is event-detected by the same agent whose events it counts, so its zero carries no information. A Gate-tier action was applied first and offered after, and the counter stayed at zero through it | no deterministic trigger for either counter; no rule that binds a Gate to *effect* rather than to whether stopping feels acceptable | (i) P16's counters get a deterministic trigger or are retired: e.g. any commit whose DEC/trailer says "applied before the Gate" increments `pushback_dismissed` mechanically; (ii) an action that changes a shared environment, deletes a resource or spends money is Gate-tier by **effect**, never by whether the alternative is worse; (iii) keep the obligatory devil's-advocate pass — it is the mechanism that actually found things |
| **T5 — One quantity, several records, several values** (M9, M10, M11, M12) | Every one of these was reconcilable from git — the history is complete and honest enough to audit | `fix_rounds`, health history, finding counts and commit subjects each had a different writer, and the cited source did not contain the number | no single writer for outcome metrics; no check that a summary's cited source actually holds the figure | one `metrics` computation (git + state) produces the numbers; every artefact quotes it verbatim, with the command. A hand-typed count in a summary is a review finding. Health history is appended by the same write that computes the score |
| **T6 — The observer is switched off** (M13) | COMPOUND's own reading compensates, and it found more than any previous sprint's | Eight monitoring axes exist and none of them ever ran; the absence is invisible in `/gse:status` and in the dashboard | no visible "coach disabled" state; no default-on for Full mode | either enable the coach by default when `lifecycle.mode: full` (and let HUG switch it off), or surface `coach: disabled` in `/gse:status` and `/gse:health` so the missing signal is a stated fact rather than an assumption |

### Calibration Falsifiability Review

_Three `plan-summary.md` archives now carry an outcome-metrics section (sprints 3, 4, 5). Confronted with the methodology's own constants:_

| Constant | Value | Observed (sprints 3 / 4 / 5) | Reading |
|---|---|---|---|
| Sprint complexity budget | 3 points (`config.yaml`) | 3 / 3, 1 / 3, 2 / 3 delivered — **6 of 9 (67 %)** | not contradicted as a *ceiling*, but it measures the wrong thing: sprint 5 spent ~10 fix passes repairing a 2-point task and `complexity_budget` still reads 3.3, because points count delivery, not effort. A second "repair effort" metric is missing, not a different budget |
| Findings density | — (no constant) | 20 / 20 / **28** findings for 3 / 1 / 2 delivered points — **6.7, 20, 14 findings per point** | density per point tracks the rework; density per sprint hides it. Sprint 4's single point came with 20 findings, three of its four HIGHs being the deferral misreported (sprint-4 `plan-summary.md`). The metric to watch is findings per point, not per sprint |
| P16 pushback threshold | beginner 3 / **intermediate 5** / expert 8 | `consecutive_acceptances` **0 / 0 / 1**; `pushback_dismissed` 0 / 0 / 0 | **contradicted as a measurement, not as a threshold.** The user challenges outputs continuously (profile evidence: "asks for the counter-argument", "rejects ceremony and filler"), so the behaviour is present and the counter is not seeing it. Raising or lowering 5 would fix nothing |
| Root-cause escalation threshold | beginner 2 / **intermediate 3** / expert 4 | `fix_attempts_on_current_symptom` **0 / 0 / 0** across 10 fix passes in sprint 5 | same defect one level up: the same symptom class (state in prose, not in fields) recurred at RVW-053 (sprint 3) → RVW-080 and RVW-093 (sprint 5) and never reached the devil-advocate escalation, because nothing incremented the counter |
| Full mode's own review trigger (DEC-006) | "after sprint 4 — if Full's ceremony consumed more than half the sprint's time for no finding a manual REVIEW would have missed" | sprint 5: 28 findings, 24 blocking, none of them a build defect; the ceremony found the evidence defects a manual pass had missed twice before | the trigger did **not** fire: Full mode paid for itself again. Keep it |

**Conclusion:** no threshold needs a new number. Two need a deterministic trigger (T4), and the budget needs a
companion effort metric. That is a proposal, not a decision — the report goes through the same optional closure
Gate as the observations above.

### Closure Gate Outcome

- **Observations collected:** 14 (M1–M14)
- **Themes identified:** 6 (T1–T6)
- **Route chosen:** **pending — the Gate was not presented.** This run was delegated to a fresh context and its write scope was fixed to four files, so the 3-option closure Gate (local export / tickets / both / Discuss) is left to the orchestrator with the user. Recommendation, if asked: **both**, with the cap at 3 — T1, T2 and T4 are the three that carry concrete evidence and a mechanical fix.
- **References:**
  - `methodology-feedback.md`: **produced, but incomplete** — written *during* the sprint (its own header says so), it documents **D1 only** (the dashboard parser, M1/M2). The other 12 observations are in this section, not in that file; extending it was outside this run's write scope.
  - `compound-tickets-draft.yaml`: **not produced** — no Gate, no tickets. Note on routing: `config.yaml → github.upstream_repo` resolves to `https://github.com/fs-dlh/miniproject`, which is **this project's** tracker (where advisor tickets #1, #3, #4 live), not the GSE-One plugin repository; no plugin manifest was found. `gh` is present, so dedup could run if the user picks option 2 or 3; it was **not** run.
- **Workflow ledger:** 0 raw observations from 0 axes — `coach.enabled: false`; nothing to condense. `status.yaml` was not written by this run (outside its write scope), so the ledger is untouched.

## Axe 3: Competency Capitalization

_Everything below is inferred from the record. Where the record is silent, it says so._

### Learning Notes Updated / Created

| LRN- | Topic | Source (sprint evidence) | Note file |
|---|---|---|---|
| — | — | none created | — |

**Why none:** `profile.yaml → dimensions.learning_goals: []` and `contextual_tips: false`, and no `docs/learning/` note exists for sprint 5. Nothing was invented to fill the table.

### Competency Map Updates

`profile.yaml` carries **no competency map** (no `competencies:` key; sections are `user`, `dimensions`, `inferred`, `evidence`, `provenance`). There is nothing to update, so the table records observations that a future map would be built from.

| Area | Before | After | Evidence |
|---|---|---|---|
| Deploy identity vs. evidence identity | not recorded | **strong**: chose to recreate the deployment as `v01` and supersede the evidence rather than edit it (DEC-013) | "Rewriting TCP-011 to say `v01` would have made the evidence describe a deployment that never happened there" — the user's own reasoning, recorded in the DEC |
| Holding a distinction the agent blurred | not recorded | **strong**: refused to count the deploy evidence as the container level (DEC-018, option c excluded) | DEC-018 options table |
| Acting where the harness cannot | not recorded | **demonstrated**: ran `chmod 600` on the two token files himself; the finding is explicitly recorded as *not* machine-verified because the agent's shell could not touch those paths | RVW-088 evidence line |
| Reporting a symptom precisely enough to be root-caused | not recorded | **demonstrated**: reported "the dashboard does not reflect the review findings", which led to the parser defect (D1) | methodology-feedback.md D1, "Symptom, reported by the user" |
| Writing application code this sprint | not recorded | **no evidence either way** — all commits are authored `fs-dlh <faruk.sari@ai.dlh.lu>`, which is the single configured git identity, so the record cannot separate the user's commits from the agent's | `git log` author fields |

### Proactive LEARN Proposals

1. **Evidence contracts — what makes a record checkable by someone who was not there.** The sprint's own subject, and the user did the hardest part of it himself (DEC-013). A 5-minute overview would name the three properties this sprint discovered: an ordering invariant, a machine-produced witness, and a validator with a negative control.
2. **Gate timing — why "apply, then disclose" is not a Gate even when the outcome is right.** DEC-012 is the worked example: the settings were correct and the process was still a deviation (RVW-096). The distinction is worth one session because it is the one the integrity findings keep landing on.

_These are proposals; the P14 preamble is offered at the next activity start, not here._

## Integration Outcomes

*Populated by `/gse:integrate` (Axe 2 routing) — runs after COMPOUND. Empty until integration runs.*

### Submitted Issues

| Source observation | Target | Issue URL |
|---|---|---|
| — | — | — |

### Deferred

| Source observation | Reason | Re-propose when |
|---|---|---|
| T1–T6 (all six themes) | the closure Gate was not presented; no route chosen | the user answers the Gate, or the same theme recurs next sprint |

## Summary

### Key Metrics

| Metric | Value |
|---|---|
| Items completed | 1 task delivered (TASK-010, 2 pts) + 24 blocking findings fixed in 9 fix commits and 1 close commit |
| Complexity consumed | 2 of 3 points (`complexity_budget` 3.3 at delivery — points, not effort) |
| Review findings resolved | 24 of 28 (4 LOW open: RVW-097…100) |
| Learning notes generated | 0 |
| Health score delta | 8.6 at delivery, "up from 6.1 measured with 24 findings open" (release.md:73). No prior-sprint figure is comparable: `health-history.yaml`'s last row is sprint 3's 9.2 and carries its own warning that the trend line is discontinuous by construction |

### Top 3 Takeaways

1. **The deepest defect of the sprint was in the tooling, not the code.** Three separate readers reported success while reading nothing: the dashboard (fixed during this sprint — it now counts 95 findings across sprints 2–5), `counters.py health` (still blind: verified today, it can never see a transition) and `project-audit.py` (still blind to a REQ that lost its `**Priority:**` bullet — it returned `"findings": []` in this run until the bullet was restored, after which it correctly reported `AUD-001`). The antidote already existed in the codebase as TST-038's negative control; it was never applied to the tools.
2. **The sprint's reusable idea is small and strong:** a claim is evidenced when the record contains an interval that must straddle the event *and* a line the false state cannot produce. Everything that passed review in this sprint did exactly that; everything that failed was a sentence with more confidence than its evidence.
3. **Nothing about REQ-006 has improved.** 0 of 3 criteria verified, no verifier scheduled, `Must` — and it was invisible to the traceability check for exactly one sprint, because the file lost one bullet. The check sees it again after the carry-over repair (`AUD-001`), which only makes the gap louder. DEC-010's own review trigger says sprint 6 either schedules TASK-004 or retires the requirement — it has been deferred twice; the next would be a third.
