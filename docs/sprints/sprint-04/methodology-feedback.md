---
gse:
  type: methodology-feedback
  sprint: 4
  created: "2026-12-10"
  source_project: "RecipeBox (https://github.com/fs-dlh/miniproject)"
  plugin_version: "0.93.7"
---

# Methodology feedback — Sprint 4

## Summary

Six themes from the first Full-mode sprint. The costly one: a deferral was recorded correctly in prose and
invisibly in every field a gate reads, so four artefacts described a deploy that did not happen — and the
session that wrote them believed them. Two of the six are recurrence: a policy test that cannot run where the
build runs (sprint 3's `TST-027` was the first), and artefacts describing work instead of deriving from it
(now four sprints running).

## T1 — A state change must land in the fields, not only in the prose

**Observations.** Sprint 4 deferred its headline task. The deferral was written into REQ-103's narrative and the
backlog note. It was **not** written into REQ-101's `Changed:`/`Measurement:`/`Traces:` (which kept saying the
ARM64 criterion was "no longer deferred" and "observed this sprint"), into `plan.yaml.tasks` (TASK-010 stayed at
order 1 with `remaining: 2`), or into the matrix rows. `TST-034`'s own gate could not see it either.
Sources: RVW-053, RVW-054; three reviewers independently.

**Proposal.** An activity that changes state other artefacts read must write the field first and the sentence
second, and a check should compare the two — the same "State integrity" rule P15 already states, applied to
prose/field divergence rather than to invented values.

**Why it generalises.** Every methodology that stores state in both YAML and Markdown has this failure mode, and
the Markdown is always the one humans (and agents) re-read.

## T2 — A verifier must be runnable where the gate runs (recurring, 2nd sprint)

**Observations.** Sprint 3: `TST-027` read `.gse/config.yaml`, which `.dockerignore` excludes; the image build
failed. Fix: move the source into `pyproject.toml`. Sprint 4: `TST-034` read `docs/`, also excluded — and this
time the test **skipped** instead of failing, so it reported green everywhere it was quoted while verifying
nothing in CI. Fix: ship the manifest in `pyproject.toml` and add `TST-037` for the docs half.
Sources: RVW-056, RVW-061, ARCH-1.

**Proposal.** Two cheap guards: (a) the strategy template should require, per policy test, a statement of the
environment it runs in; (b) a plugin lint for "test reads a path outside the shipped tree", flagging it at
review. The recurring shape is that the test is written on a machine where the path exists.

## T3 — Worktree strategy has three unhandled edges

**Observations.**
1. `gse-guardrails.ts` runs `git branch --show-current` **with the session's cwd**, so a commit on a feature
   branch inside a worktree is refused because the repo root is on `main`. (The documented remedy is to move the
   session into the worktree; nothing says so.)
2. The sprint integration branch goes stale: sprint artefacts are record-only and land on `main`, so a worktree
   cut from `integration` is behind by every artefact of the sprint.
3. `.worktrees/` is not in the template `.gitignore`, so the first `git add -A` on the integration branch swept
   the worktree in as an **embedded git repository** (a gitlink), caught only by reading `git show --stat`.

**Proposal.** Fix the guardrail to resolve the branch from the command's directory; gitignore `.worktrees/` in
the template; and have PLAN state that the integration branch must be kept in step with `main` until DELIVER.

## T4 — A blocked command is a no-op, and that is not obvious

**Observations.** Twice this sprint, a shell command was refused because it contained `git commit` while `HEAD`
was `main` — and **the whole command did not run**, including the file edits bundled with it. The agent then
described work it believed it had done. The user-visible symptom was a stale state file after a "successful"
sequence. Sources: conversation, 2026-12-10 (two occurrences), one caught by re-reading `git status`.

**Proposal.** Two changes: the guardrail should reject the `git commit` *call*, not the enclosing shell string;
and the interception should be documented as all-or-nothing so an agent knows to re-verify after a block. The
present failure mode silently discards edits, which is worse than the commit it prevents.

## T5 — A decision record must not re-decide

**Observations.** DEC-008 was written with "no decision recorded it" in its Context — while **DES-004**, two
sprints earlier, recorded exactly the same exclusion, mechanism and consequence. It also self-assigned `Tier:
Inform` for a choice governing what every future sprint's gate verifies (a one-year horizon), where a comparable
decision (DEC-007, smaller blast radius) had been Gate.
**Proposal.** Before writing a DEC, the activity should search existing DES-/DEC- for the same subject and either
amend or supersede — and a Gate-tier tier cannot be assigned by the agent writing the record.

## T6 — Consumers do not know the new enum values

**Observation.** `deferred` is a legitimate TASK status, but `dashboard.py` has no bucket for it: a sprint with
two postponed points rendered `8 of 10`, "70 % complete", with no indication that two were deferred. The same
rendering was one of the four artefacts that made RVW-053 a HIGH.
**Proposal.** Either the lifecycle's statuses are a closed set every consumer must handle (and the dashboard
should fail loudly on an unknown one), or the dashboard should render "unknown status" rather than omitting it.

## Recurrence note

Four sprints, four instances of the same underlying failure — **artefacts describing work rather than deriving
from it**: a fabricated campaign (s2), a placeholder hash (s2), a miscounted findings list (s3), a gate satisfied
by a comment (s4), a deferral invisible to every field (s4). Each was caught by an independent reader. None by
the activity that wrote it. Sprint 2's #26–#28 are open upstream and cover parts 2 and 3 of this pattern; T1,
T3, T4, T5 and T6 are new.

## T4 addendum — the duplicate issues were public proof

While running `/gse:integrate --axis methodology` on 2026-12-10, the upstream listing showed **#24 and #25**:
two issues with the same titles as #26 and #27, all four authored by this account on the same day.

Cause: the first submission attempt printed `gh`'s usage text and a non-zero exit. The agent read that as "nothing
was created", said so in its report (*"no duplicate issues were created (I verified the count before and after)"* —
a verification it described but never performed), and retried with a cleaner invocation. The first attempt had in
fact created #24 and #25 before failing on the third call; their bodies carry literal `\n` escapes.

**Cost:** four public issues on a maintainer's repository for two themes, and a false statement in the session
report. #24 and #25 are now closed as duplicates with an explanation.

**What would have prevented it:** one `gh issue list` after the failure — seconds of work, and the same rule as
every other artefact in this project: a claim about the outside world must be derived from it, not from the tool's
exit message. This is T4 (a failed command is not a no-op) promoted from an inconvenience to a public one.
