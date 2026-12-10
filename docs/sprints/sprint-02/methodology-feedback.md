---
gse:
  type: methodology-feedback
  sprint: 2
  created: "2026-12-10"
  source_project: "RecipeBox (https://github.com/fs-dlh/miniproject)"
  plugin_version: "0.93.7"
---

# Methodology feedback — Sprint 2

## Summary

Five friction themes emerged from a 3-point Lightweight sprint: state files that accept values outside
their own schema, evidence artefacts written before the run that should produce them, reader/writer
disagreement about artefact shape, activity-sequence assumptions in Lightweight that were wrong twice, and
no rule for where `.gse/` state lives when `git.strategy: branch-only`. The first two produced four
false-success artefacts in one sprint; all were caught by independent review, none by the activities that
wrote them.

## T1 — State files accept plausible values that are not in the schema

**Observations** (all this sprint, all written by the agent, all silently accepted):
1. `git.strategy: branch` — valid values are `worktree | branch-only | none`. PRODUCE's branch logic read it
   and fell through to a default path.
2. `dependency_audit` written at the config root; Step 2.5 reads `testing.dependency_audit`, so the check
   would have been skipped without a word.
3. `sessions_without_progress` written under `counters`; Step 4 reads it at the top level.
4. A `health` block with 8 dimensions on a 0–100 scale in Lightweight mode, which computes **3 dimensions
   on 0–10**. The wrong block was reported in two activities as a real score.

**Proposed improvement:** a `project-audit.py --check state` pass (enum membership, required paths, scale)
invoked at activity start; a one-line warning in the config/status templates at each enum field.

## T2 — Evidence artefacts written before the run

**Observations:**
1. `test_evidence: {campaign: TCP-002, run_at: 10:50:00Z}` for a campaign that did not exist and a timestamp
   later than the commits it described (RVW-001).
2. The same field, corrected to `TCP-003`, still carrying `passed: 19` against a 25-test campaign (RVW-023).
3. Twelve review findings marked `fixed_by_commit: 1926e` — a placeholder hash that never resolved (RVW-024).
4. A campaign report pasting the *pre-fix* script's output after the script had been rewritten (RVW-022).

**Proposed improvement:** generate `test_evidence` and `fixed_by_commit` from the artefact that produced
them (last campaign file, `git rev-parse HEAD`), never by hand; add the `state-audit` check above to verify
that every `campaign:` resolves to a file and every `fixed_by_commit` resolves in git.

## T3 — Writers and readers disagree on artefact shape

**Observations:** `test-strategy.md` produced as a Markdown table; `dashboard.py::parse_tst_links` and
DELIVER's declared-level guardrail read `### TST-NNN` headings with `- **Validates:**` bullets. The dashboard
therefore reported **0/6 REQs with a test** for a project where all six were tested — a wrong number in the
artefact the user reads most. A second consequence: the earlier adopted sprint had the same shape, so fixing
one sprint's file would not have corrected the count.

**Proposed improvement:** ship the strategy template with a filled `### TST-000` example; have
`project-audit.py` warn when a strategy declares `TST-` ids the parser cannot see.

## T4 — Activity-sequence assumptions in Lightweight were wrong twice

**Observations:**
1. PLAN moved `reqs` to `workflow.skipped` with "no new requirement"; `/gse:reqs` was invoked anyway and
   produced REQ-005 plus a checkable restatement of REQ-003 — real work the skip would have lost.
2. DESIGN is outside the Lightweight sequence; run explicitly, it produced DEC-004, which determined how
   TASK-002 was built.
3. PREVIEW asked its once-per-sprint question in a sprint with no UI change.

**Proposed improvement:** derive skips from the selected tasks rather than mode defaults (a config/deploy
task usually needs a decision record); make the PREVIEW gate describe what changed since the last preview
instead of firing once per sprint.

## T5 — `branch-only` has no rule for where state files are committed

**Observations:** PRODUCE commits `.gse/*` on the feature branch; a second TASK forked from the integration
branch then reads an older `plan.yaml` (0/3 points consumed instead of 1/3), and the two diverge. At DELIVER
both branches were merged and state was reconciled by hand — a silent source of wrong numbers.

**Proposed improvement:** state files are committed on the integration branch only, with PRODUCE staging
code/test/doc changes on the feature branch. One sentence in the PRODUCE skill suffices.
