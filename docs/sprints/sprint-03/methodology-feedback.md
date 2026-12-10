---
gse:
  type: methodology-feedback
  sprint: 3
  created: "2026-12-10"
  source_project: "RecipeBox (https://github.com/fs-dlh/miniproject)"
  plugin_version: "0.93.7"
---

# Methodology feedback — Sprint 3

## Summary

Five themes from a 3-point Lightweight sprint whose goal was, ironically, closing evidence gaps. The most
serious: a test that could run on the host but not in the image, because it read a path the Docker build
excludes. Second: the same class of defect as sprint 2 — numbers and identifiers typed beside artefacts
instead of derived from them — now in its third sprint, still without the audit that would make it
impossible.

## T1 — A test that cannot run where the code is deployed

**Observation.** `TST-027` read `.gse/config.yaml`. `.dockerignore:8` excludes `.gse/`, so the image build
failed at collection from the moment the test was added; 27 tests passed on the host and
`docker build` failed at `RUN ${TEST_CMD}`. The sprint's own evidence table declared the container level
"covered" by campaigns that predated the test — the code being delivered had never been built.
**Source:** `.dockerignore:8`, `Dockerfile:30-31`, `tests/test_policy.py:20`; delivery-integrity pass,
sprint 3.
**Proposed change:** a packaging-sensitivity check for tests that read non-code paths (state directories,
sprint artefacts), or a rule that the image build runs before a sprint can be declared deliverable.
**Why it generalises:** any project with a "test reads project metadata" pattern hits this the moment the
metadata is excluded from the deployment artefact.

## T2 — Numbers and identifiers typed beside artefacts (recurring, third sprint)

**Observations, chronological:**
1. `test_evidence: {campaign: TCP-002, run_at: 10:50:00Z, passed: 19/19}` — no such campaign, impossible
   timestamp (sprint 2, RVW-001).
2. The same field corrected to `TCP-003` but still `19/19` against a 25-test campaign (sprint 2, RVW-023).
3. Twelve findings marked `fixed_by_commit: 1926e` — a placeholder that never resolved (sprint 2, RVW-024).
4. A review that reported "21 findings — 3 HIGH, 16 MEDIUM" for a file containing 20 — 3/15 (sprint 3,
   RVW-052).
5. `fixed_by_commit: HEAD` — which resolves to the review commit, containing no fix (sprint 3).

Every one was caught by an independent reader; none by the activity that wrote it. The proposal from
sprint 2 — generate evidence from the artefact, and audit that every campaign id and commit hash resolves —
was exported and not implemented, and the failure recurred twice more.
**Proposed change:** ship the audit. `project-audit.py --check state` should resolve every
`test_evidence.campaign` to a file in `test-reports/`, every `fixed_by_commit` through `git rev-parse`, and
recompute every count from the artefact it describes. Until that exists, the same finding will be reported
every sprint.

## T3 — Evidence superseded without repointing

**Observations.** A new campaign file was written for the new code, but `backlog.yaml` still cited the old
one; the strategy's topology numbers lagged two rounds of edits ("25 of 45"; the real matrix is 33 checks
per property over 3 routes × 3 languages + 2 English-only routes); a block deletion meant to remove a
duplicated TST-027 section also removed the live TST-028…031 declarations.
**Proposed change:** make "supersedes" an explicit field on a campaign, and add a pre-DELIVER check that the
newest campaign for a task is the one cited. For deletions, require a "did I remove more than the duplicate"
diff review — the deletion was silent because nothing displayed the removed range.

## T4 — Predicted skips were wrong again

**Observations.** Sprint 2: PLAN skipped `reqs` ("no new requirement") and `/gse:reqs` produced REQ-005;
DESIGN sat outside the Lightweight sequence and produced DEC-004. Sprint 3: `preview` was skipped with "the
screens are unchanged" while one CSS rule changed rendered geometry (`.brand` 95×29 → 95×44).
**Proposed change:** derive skips from the selected tasks' *diff surface* rather than a prose description of
the sprint, and re-check the skip list after PRODUCE — a skip justified before the code was written is a
prediction, and predictions here have a 0/3 record.

## T5 — Review briefs that lead the reviewer

**Observation.** My brief to the ux reviewer stated that the language switcher was uncovered; it *was*
covered, because it lives in the base layout, and the reviewer said so before answering. A leading premise
invites agreement or a false finding, and spends the reviewer's credibility on the agent's error.
**Proposed change:** state premises as questions in the brief ("confirm or refute: the switcher is
uncovered") and require an explicit confirmation line in the return.
