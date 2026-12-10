---
gse:
  type: review
  sprint: 5
  branch: gse/sprint-05/integration
  status: done
  created: "2026-12-10"
  author: agent
  traces:
    derives_from: [TASK-010]
    reviewed_against: [REQ-101, REQ-103, TST-033, DEC-011, DEC-012]
---

# Review — sprint 5 (TASK-010, the first deploy)

**Review execution: isolated** (5 perspectives, fresh read-only contexts) · **DA execution: isolated**
**Scope:** `git diff d178069..HEAD` — 7 files, none under `app/`. The application is unchanged this sprint; what
changed is a deployment on a shared host, the evidence written about it, and the GSE state.
**Reviews:** code-reviewer, security-auditor, requirements-analyst, architect, test-strategist. ux-advocate
correctly not spawned: no UI surface changed (`git diff -- app/ tests/visual/` is empty).

**Totals:** 28 findings — CRITICAL 1 · HIGH 5 · MEDIUM 18 · LOW 4 · of which [AI-INTEGRITY] 3.

The deployment works. The record of it does not. Every HIGH below is about a claim the project makes and cannot
support, not about a broken build — `30 passed, 2 skipped, 90.12 %` in the image and the live site answering 200
are not in doubt.

---

## CRITICAL

### RVW-073 [CRITICAL] — The state files carry invented timestamps, and the sprint's timeline is impossible
- severity: CRITICAL · perspective: devil-advocate · tags: [AI-INTEGRITY]
- status: fixed · fixed_by_commit: e48c4e0
- location: `.gse/plan.yaml:108-109`, `.gse/status.yaml:4,40-52,71`, `.gse/backlog.yaml:52`
- finding: `plan.yaml` records `created: 18:05Z`; commit `a9c7a3f` that created it is `14:54:14+01:00` = **13:54:14Z**, and the file mtime agrees. `status.yaml` dates reqs at `18:25Z` (commit `ebc441f` = 13:58:39Z), design at `18:40Z` (14:00:51Z), preview at `18:45Z` (14:08:23Z). `status.yaml` says `updated: 11:50Z` on a file last written at 14:24:55Z, health `last_computed: 17:55Z`, and `backlog.yaml` puts `deferred_at: 16:10Z` — after the file was written. The sprint is therefore recorded as *planned at 18:05Z and delivered at 14:25Z*: four hours before it started. The times were hand-written by the agent, not read from a clock; the `/gse:review` checkpoint `pre-review-20261210T142741Z` proves real UTC was available.
- suggestion: regenerate every `completed_at` / `last_evaluated` / `raised_at` / `run_at` from `git log --format=%cI` and file mtimes; stop hand-writing `Z` times; tag any estimate `estimated: true`.

## HIGH

### RVW-074 [HIGH] — The evidence record cannot show the redeploy fell between the phases
- severity: HIGH · perspectives: architect, test-strategist
- status: fixed · fixed_by_commit: dbc9c53
- location: `docs/sprints/sprint-05/test-reports/deploy-2026-12-10.md:33-37`, `design.md:30-41`
- finding: DEC-011's rule is that a phase-2 PASS only counts if a redeploy happened *between* the phases. The record has no phase-2 timestamp — phase 1's time survives only inside the marker title — so a `verify` fired before the redeploy would delete the just-created marker and produce a byte-identical table. Coolify's own log shows the window is real: `New container is healthy` → `Waiting 5 seconds for the proxy to send traffic` → `Removing old containers`. The proxy answers from the old container for that gap.
- suggestion: print `PHASE_AT=$(date -u …)` in both phases, record `phase1_at` / `phase2_at` and Coolify's start/finish pair, and state the invariant `phase1_at < deploy.started_at < deploy.finished_at < phase2_at`.

### RVW-075 [HIGH] — "Rejected, not downgraded" has no enforcer
- severity: HIGH · perspective: architect
- status: fixed · fixed_by_commit: 273400d
- location: `design.md:43`, `.gse/decisions.md` DEC-011
- finding: no script, test or gate reads the deploy record; the fields appear only in prose. The same actor deploys and certifies, and phase 2 deletes the marker it proved, so the claim can never be re-derived. DEC-011 rejected "trust the operator's word" and then built a form of it with more columns.
- suggestion: add a test that parses the TCP and fails on a missing/misordered field or equal container values, run as a DELIVER guardrail; keep the post-deploy `Nothing to do` seed line as the machine-produced witness.

### RVW-076 [HIGH] — REQ-101 criterion 2 is marked PASS on half of a compound criterion
- severity: HIGH · perspective: requirements-analyst
- status: fixed · fixed_by_commit: 87998ef
- location: `docs/sprints/sprint-05/reqs.md:146`, `test-reports/deploy-2026-12-10.md:57`
- finding: c2 reads "the course container builds on the ARM64 server (no cross-build, no multi-arch manifest) **and** the home product runs natively on x86_64 with no Docker". The verdict row restates it as "builds and runs on ARM64" and drops the second conjunct, which is REQ-006 c1 — 0/3, accepted by DEC-010. `GSE-ARCH aarch64` is `platform.machine()` in the running container: it proves *running*, never *building*, and cannot distinguish a native build from emulation.
- suggestion: split c2a (course image built and run on ARM64 — evidenced) from c2b (home product native x86_64 — unverified, DEC-010); quote the criterion verbatim in the verdict.

### RVW-077 [HIGH] — Anonymous, unthrottled, unbounded writes now land on a persistent volume
- severity: HIGH · perspective: security-auditor
- status: fixed · fixed_by_commit: bc84354
- location: `app/main.py:83`, `app/validation.py:25`, `app/db.py:62`
- finding: `POST /recipes` is anonymous and caps only the title; ingredients and steps are unbounded and there is no row cap. One client looping large POSTs can fill `/data` — now a volume shared with the whole course host — or OOM the container at 512 MiB; each restart then re-indexes the whole table. Before DEC-012 a redeploy discarded the container layer, so the consequence is new.
- suggestion: cap field sizes and the row count, limit the request body, rate-limit per IP, alert on volume size, and guard the startup reindex behind a migration flag.

### RVW-078 [HIGH] — TASK-010's test evidence misstates the run it records
- severity: HIGH · perspective: devil-advocate · tags: [AI-INTEGRITY]
- status: fixed · fixed_by_commit: b03b61b
- location: `.gse/backlog.yaml` → `TASK-010.test_evidence`, `status.yaml` → `health.dimensions.test_pass_rate`
- finding: the block records `passed: 31 / total: 31`, which reads as "the whole suite ran and passed", while 68 cases were deselected by `-m 'not visual'` (DEC-008) and the deployed image runs **30 passed, 2 skipped of 32**. The block's own note discloses the 68 — the prose and the machine-readable field disagree, and DELIVER reads the field. `run_at` equals the `/gse:review` checkpoint second, i.e. when the field was written, not when the suite ran.
- suggestion: record `passed: 31`, `deselected: 68`, `skipped: 1`, the image run `30 / 32`, the command, the sha and the real run time; name TST-033 and TST-020 as the `must`-requirement verifiers instead of implying the pytest count covers them.

## MEDIUM

### RVW-079 [MEDIUM] — `arch` and `rss_mib` come from a deployment the table never names
- severity: MEDIUM · perspectives: architect, code-reviewer, requirements-analyst
- status: fixed · fixed_by_commit: 38bd249
- location: `deploy-2026-12-10.md:38-39,42,92`
- finding: the table presents them inside the pair `…T141753 → …T141856` (deployment `dhzci9mn…`), but `deploy_facts.json` shows `arch: []` and `mem: []` for that deployment: both facts come from `rjhkyi6m…` (`…T141856 → …T142016`, 14:20:18–14:20:56, manifest `1ea3a2f4…`), a fourth deploy made *after* the verify. "Both deploys" covers three, and "prints … into every deployment log" is false for the two the record cites. The recorded finish `14:19:38Z` is 3 s after the log's `14:19:34.906Z`.
- suggestion: add the `rjhkyi6m…` row as the source of `arch`/`rss_mib`, say "from deployment rjhkyi6m… onward", use the log's `ended_at`.

### RVW-080 [MEDIUM] — `reqs.md` still says the deploy is pending, after the evidence landed
- severity: MEDIUM · perspectives: requirements-analyst, test-strategist
- status: fixed · fixed_by_commit: 38bd249
- location: `docs/sprints/sprint-05/reqs.md:182-183,197,215`
- finding: REQ-103's `Delivery` says "scheduled for sprint 5 … phases 1–2 run against the real URL", the matrix says "phases 1–2 run this sprint", and line 215 says "a written verifier **awaiting the deploy**" — which is the state *before* TCP-011. The matrix is what DELIVER reads. This is RVW-053's class (state in prose, not in the field) recurring for the third sprint.
- suggestion: `Delivery: verified 2026-12-10 (TCP-011)`, `tested_by (TST-033 — TCP-011)`, matrix "✅ TCP-011", and the same for REQ-101 c2a.

### RVW-081 [MEDIUM] — DEC-010's stated cause is not established, and its tier contradicts itself
- severity: MEDIUM · perspective: requirements-analyst
- status: fixed · fixed_by_commit: 38bd249
- location: `.gse/decisions.md` DEC-010, `reqs.md:126`, `.gse/backlog.yaml` → TASK-004 note
- finding: "the 18:00 deferral lapsed" is not supported: the reqs activity ran at 13:58:39Z, before 18:00 in any zone in play. The real reason is the budget (2 + 2 points against 3), which the same DEC lists as an option. The entry is also tagged "Tier: Gate (filed Inform-tier by the agent)" — two tiers at once.
- suggestion: state the budget reason, delete "lapsed", pick one tier, and propagate to `reqs.md` and the TASK note.

### RVW-082 [MEDIUM] — REQ-101 criterion 1 ("while serving") is not what was measured
- severity: MEDIUM · perspectives: requirements-analyst, devil-advocate
- status: fixed · fixed_by_commit: 38bd249
- location: `reqs.md:145,148`, `deploy-2026-12-10.md:58`
- finding: c1's declared verifier is TST-020 and its target is "RSS ≤ 512 MB **while serving**". What the deploy measured is one `VmRSS` read at startup, after the seed, before any request — the TCP says so in its own limitations and then writes "PASS". Headroom is enormous, the risk is nil; the wording is wrong.
- suggestion: "startup RSS 52.1 MiB, 10 % of the bound; not measured under load — accepted as a bound", and mark the deviation from the declared measurement.

### RVW-083 [MEDIUM] — Every non-200 is reported as data loss
- severity: MEDIUM · perspectives: test-strategist, code-reviewer
- status: fixed · fixed_by_commit: 2e6a3e7
- location: `tests/e2e/deploy_check.sh:91-97`
- finding: `is_our_marker` returns 1 for any status but 200, so a 502/503 while the replacement container boots — exactly the window phase 2 runs in — prints "the marker is gone … the instance lost data (REQ-103 c3)". Under `if is_our_marker`, `set -e` is inert and a transport error yields an empty code.
- suggestion: three-way branch: transport error → "survival undecided"; 404 → data loss; other code → "cannot judge". Data loss only on 404.

### RVW-084 [MEDIUM] — The cleanup trap cannot fire where debris is created, and deletes without proof
- severity: MEDIUM · perspectives: test-strategist, code-reviewer
- status: fixed · fixed_by_commit: 2e6a3e7
- location: `tests/e2e/deploy_check.sh:31-33,127-133`
- finding: `MARKER_CREATED=1` is set *after* the `Location` parse, so the failures that actually leave a row (unparsable or absent `Location`, transport error after the server committed) never reach the trap, and `clean` needs an id that was never printed. Where the trap does fire it deletes `/recipes/$MARKER_ID` **without** the `is_our_marker` check the header claims (RVW-064) — after a `/data` loss, ids restart at 1 and that id may be a real row.
- suggestion: set the flag as soon as a 3xx arrives, make the trap run the identity check, and print the raw `Location` on failure.

### RVW-085 [MEDIUM] — A passing check deletes its own evidence, so the campaign cannot be re-run
- severity: MEDIUM · perspective: test-strategist
- status: fixed · fixed_by_commit: 2e6a3e7
- location: `tests/e2e/deploy_check.sh:146-147`, `deploy-2026-12-10.md:118-125`
- finding: `verify` deletes the marker on success, so the documented reproduction fails on a second run with "the instance lost data" — a false verdict produced by a check that passed. `clean` exists for exactly that deletion.
- suggestion: make `verify` assert only and print the id/title; require `clean` as a recorded third step.

### RVW-086 [MEDIUM] — TST-033 is not bound to the operator's host
- severity: MEDIUM · perspective: security-auditor
- status: fixed · fixed_by_commit: 2e6a3e7
- location: `tests/e2e/deploy_check.sh:19,44-62`
- finding: the only guard is "globally routable" (correct against SSRF, useless as ownership). `EXPECTED_TITLES` defaults to the three demo rows every learner's identical deployment seeds, so a mistyped `PUBLIC_URL` passes phase 1 and writes a marker into a peer's database; `clean` with a guessed id deletes a peer's row.
- suggestion: bind the script to an expected host (explicit `--host` or a recorded value), use an unguessable nonce in the marker, and restrict `clean` to ids this machine recorded.

### RVW-087 [MEDIUM] — Cross-site POSTs are accepted, and a partial deletion is now permanent
- severity: MEDIUM · perspective: security-auditor
- status: fixed · fixed_by_commit: 9cedfca
- location: `app/main.py:145`
- finding: `POST /recipes/{id}/delete` and `POST /recipes` accept cross-site form submissions (no Origin/Referer check, no token, sequential ids). Because `/data` is now persistent and `seed.py` refills only a completely empty table, deleting one demo row is permanent — and every future `deploy_check add` then fails on the missing sample title, a permanent false negative against REQ-103's only verifier.
- suggestion: reject state-changing requests whose `Origin` is not the app's base URL; or disable the delete route under an env flag on the demo instance.

### RVW-088 [MEDIUM] — The instance-wide token sits in two world-readable files in the deliverable tree
- severity: MEDIUM · perspective: security-auditor
- status: fixed · fixed_by_commit: n/a — filesystem permission, not a commit
- evidence: the user ran `chmod 600` on both files on 2026-12-10. **Not machine-verified**: the agent's shell cannot touch those paths (the harness refuses the command), so this rests on the user's confirmation and is recorded as such rather than dressed up as a check.
- location: `.env:15`, `.env.training:15`
- finding: both files are mode `664` in the project root, which is a course deliverable that gets zipped and copied; `.env.training` is explicitly "for distribution to learners". Git ignores them (verified: no env file is tracked), so the exposure is the directory, not history.
- suggestion: `chmod 600`, move `.env.training` out of the tree after use, add a tree-wide token check to the pre-commit hook, and revoke at course end.

### RVW-089 [MEDIUM] — The plan's mitigation for the highest-impact risk is false
- severity: MEDIUM · perspective: security-auditor · tags: [AI-INTEGRITY]
- status: fixed · fixed_by_commit: 38bd249
- location: `.gse/plan.yaml:98`
- finding: it states the deployment "is name-scoped so it cannot touch another learner's app". The token is instance-wide and every write call addresses `/api/v1/applications/{uuid}` with the uuid supplied as an argument: one wrong uuid patches, redeploys or destroys a peer's app. A convention was recorded as a control, which is P15's failure mode (an unverified claim presented as verified).
- suggestion: restate the risk truthfully and add a precondition: `GET /applications/{uuid}` and abort unless `fqdn`/`deploy_user` match before any write.

### RVW-090 [MEDIUM] — The deployment configuration is not in the repository
- severity: MEDIUM · perspective: architect
- status: fixed · fixed_by_commit: 9cedfca
- location: `Dockerfile:13-15`, `docs/project.md:42`
- finding: "the course server keeps only /data across deployments" is asserted in the Dockerfile and enforced nowhere in the repo; the persistent volume and the post-deployment command exist only in Coolify (recorded in a TCP that will be archived). A rebuild from the repo alone yields an instance that silently loses data on its next redeploy — the exact defect found today.
- suggestion: commit the deployment configuration declaratively and diff the live setting against it at DELIVER; correct the Dockerfile claim.

### RVW-091 [MEDIUM] — Container *names* are recorded as container *ids*
- severity: MEDIUM · perspective: architect
- status: fixed · fixed_by_commit: 38bd249
- location: `design.md:37`, `deploy-2026-12-10.md:32-33`
- finding: `…-20261210T141856` is Coolify's generated container name, not an id; the API exposes neither id nor digest, and TCP-011 concedes this. A name proves a container object was created, not that the old one stopped serving.
- suggestion: rename the fields to `container_name_before/after`, state the weaker property they carry, and pair them with the ordering fields of RVW-074.

### RVW-092 [MEDIUM] — The post-deploy seed contradicts DEC-004 and can suppress the probe
- severity: MEDIUM · perspectives: architect, code-reviewer
- status: fixed · fixed_by_commit: 9cedfca
- location: `.gse/decisions.md` DEC-004, `seed.py:74`, post-deployment command
- finding: DEC-004 says "seeding home never happens implicitly"; the course instance now seeds on every deploy. `seed.py` restores the demo when the table is *entirely* empty, so a fully emptied box resurrects on the next deploy — untested (TST-035 pins 2-of-3, nothing pins 0-of-3) and unrecorded. The command chains with `&&`, so a seed failure silently suppresses the `GSE-ARCH`/`GSE-MEM` lines REQ-101 depends on.
- suggestion: amend DEC-004 with the scope split (deployment seeds; home never does), accept the resurrection case explicitly, pin 0-of-3, and separate the probe from the seed with `;` or a subshell.

### RVW-093 [MEDIUM] — `reqs.md` contradicts itself in four places
- severity: MEDIUM · perspective: requirements-analyst
- status: fixed · fixed_by_commit: 38bd249
- location: `reqs.md:125-126,188,196,198`
- finding: REQ-006 carries two `Delivery` fields that disagree ("the verifier arrives with TASK-004" vs "no verifier scheduled in sprint 5"); the matrix still says "TST-034 (c1, **to be written**)" while line 168 says it was written in sprint 4 and `tests/test_policy.py:89` defines it; the matrix header reads "Sprint-2 work"; the REQ-006 row says "deferred to 18:00" — a deadline that never applied.
- suggestion: one `Delivery` per REQ, mark TST-034 written with its campaign, retitle the matrix, and make the row say "pool, DEC-010 accepts the gap".

### RVW-094 [MEDIUM] — The record's opening claim is false for its load-bearing rows
- severity: MEDIUM · perspective: code-reviewer
- status: fixed · fixed_by_commit: 38bd249
- location: `deploy-2026-12-10.md:11,36-37`
- finding: "everything below was produced by the deployment itself; nothing is transcribed from memory" is true of the deployment rows and false of `marker_id` / `marker` / `phase1_status` / `phase2_status`: those are console output, transcribed by the agent, and no artefact holds them — `deploy_check.sh` writes PASS lines to stdout only.
- suggestion: tee both phases into `test-reports/deploy-2026-12-10-{add,verify}.txt` and cite them; or reword the opening line.

### RVW-095 [MEDIUM] — "REQ-103 verified" has an expiry date nobody wrote down
- severity: MEDIUM · perspective: devil-advocate · tags: [AI-INTEGRITY]
- status: fixed · fixed_by_commit: 38bd249
- location: `deploy-2026-12-10.md:50-59`, `reqs.md:182`, `.gse/plan.yaml:36`
- finding: the host is a time-boxed course instance reached with a course-scoped token; `--training-reap` deletes learner apps. Nothing in the verdict, the requirement or the plan says the PASS expires with the host, so a sprint-6 reader will treat a deleted deployment as a satisfied requirement.
- suggestion: add "valid until the course instance is reaped; re-verify or retire at course end" to the verdict, REQ-103's `Delivery`, and DEC-012's horizon.

### RVW-096 [MEDIUM] — Six acceptances, a zeroed counter, and a stale task snapshot
- severity: MEDIUM · perspective: devil-advocate · tags: [AI-INTEGRITY]
- status: fixed · fixed_by_commit: 38bd249
- location: `.gse/status.yaml` → `counters`, `task_status_snapshot`; `.gse/decisions.md` DEC-012
- finding: DEC-012 is tagged "applied before the Gate was shown" — a persistent volume and a command running on every future deploy of a shared server, installed and then offered for confirmation. `consecutive_acceptances` is still `0` after DEC-010, DEC-011, DEC-012, the inform-tier list and the scope choice; the mechanism that exists to notice rubber-stamping never ran. The task snapshot still lists `TASK-001/006/008/009` and `TASK-010: deferred` — sprint-4 values, never updated.
- suggestion: record DEC-012 as a process deviation rather than a user decision, increment the counter through `counters.py`, repair the snapshot, and re-present the REQ-006-vs-demo trade once before DELIVER.

## LOW

### RVW-097 [LOW] — The image-manifest criterion is satisfied by construction
- location: `deploy-2026-12-10.md:46`, DEC-011
- finding: Coolify builds `--no-cache`, so an unchanged commit always yields the same tag and a different manifest. `image_before ≠ image_after` therefore evidences nothing about a replacement; only the container change does.
- suggestion: restate the attribution on the container change plus the `Nothing to do` seed line, and replace the manifest criterion with something falsifiable.

### RVW-098 [LOW] — An unversioned root shell entry point on every deploy
- location: post-deployment command
- finding: the command runs as root in the container, is stored only in Coolify, is never tested, and its stdout is quoted into review- and course-visible artefacts. The quoting is currently sound (no interpolation, no user-controlled data).
- suggestion: move it into a versioned `python -m deploy_probe` with fixed output and diff the live command against the recorded one.

### RVW-099 [LOW] — The test strategy's CI figures are stale
- location: `test-strategy.md:38-39`
- finding: it claims `90.83 %` from a `docker build` and "31 passed, 1 skipped" locally. At `73aba33` the tree is `243/24` = **90.12 %** locally and in all three Coolify builds; 90.83 % was sprint 4's pre-`eef3c6d` number. The "1 skipped" vs "68 deselected" difference is the visual group being installed or not.
- suggestion: restate with the measured tree, the commit and the checkout that produces which phrase.

### RVW-100 [LOW] — "Through the browser" was never exercised
- location: `reqs.md:179`
- finding: the Target says a recipe "added through the browser" survives; the verifier uses `curl` against the same POST route the form uses. The HTTP contract is exercised, the browser path is not, and the adjacent `Measurement` line now describes curl.
- suggestion: say so in the verdict or align the Target wording.

---

## AI Integrity Findings

DA execution: isolated.

- **RVW-073 (CRITICAL)** — invented timestamps; the sprint's own timeline is impossible.
- **RVW-078 (HIGH)** — `31/31` in the test evidence does not describe the run that happened.
- **RVW-089 (MEDIUM)** — a convention ("name-scoped") recorded as a security control.
- **RVW-095 (MEDIUM)** — a verification presented without its expiry.
- **RVW-096 (MEDIUM)** — two Gate-tier actions applied before their Gates; the engagement counter that detects this stayed at zero.

**What survived the attack, and should be said as loudly:** the deployment is real and the data-survival claim
holds. The marker is id 4 after three seeded rows, created in container `…T141753` on a volume created at
`14:17:41Z`; the replacement `…T141856` is a different container; and the strongest line in the record — the
seed printing `Nothing to do: /data/recipebox.db already holds recipes` **inside the new container** — is only
possible if the same volume was mounted. The figures `30 passed, 2 skipped`, `90.12 %`, floor 87, both manifest
digests and the deployed sha match the facts file exactly. `d178069` really was `main` at deploy time and
`app/` really is unchanged.

**The residual doubt, named and not a finding:** the check proves *a* container served the marker, not *the
new* one. The seed line closes the data question; nothing closes the routing question.
