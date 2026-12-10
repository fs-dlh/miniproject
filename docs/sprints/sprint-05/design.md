---
gse:
  type: design
  sprint: 5
  branch: gse/sprint-05/integration
  status: approved
  carried_from: 4
  created: "2026-12-10"
  updated: "2026-12-10T14:58:13Z"
  traces:
    derives_from: [PLN-004, TASK-010]
    implements: [REQ-101, REQ-103]
    decided_by: [DEC-007, DEC-009, DEC-011]
  provenance:
    note: "No component is added. The sprint's structural question is what a deploy must record for 'survived a redeploy' to be attributable — an evidence contract, not a module."
---

# Design — Sprint 5

## What this sprint decides

The app does not change. The **deploy** changes: for the first time there is a second environment that is not the
developer's machine, and two requirements (REQ-103, REQ-101 c2) can only be verified there.

The design question is therefore narrow and strict: **what must the delivery record contain, such that a phase-2
PASS is attributable to survival rather than to the absence of a redeploy?**

## The deploy evidence record

A deploy is evidenced by one block in the sprint's TCP, with these fields:

| Field | Why it is required |
|---|---|
| `url` | the origin actually probed — not the intended one |
| `phase1_at` | wall-clock of the `add` run, **emitted by the script** (`PHASE_AT=`), never typed by the operator |
| `phase2_at` | wall-clock of the `verify` run, same source |
| `deploy_before` | the deployment that created `container_name_before`: its uuid and its **start/finish** timestamps |
| `deploy_after` | the deployment that replaced it: uuid and start/finish timestamps |
| `image_before` | image manifest of the running container **before** the redeploy |
| `image_after` | image id or digest **after** — must differ, or no redeploy happened |
| `container_name_before` / `container_name_after` | Coolify's generated **names**, not docker ids (the API exposes none); a different name proves a new container object was created — not that the old one stopped serving |
| `redeploy_at` | ISO timestamp of the redeploy, between phase 1 and phase 2 |
| `marker_id`, `marker` | the exact row created in phase 1 and looked for in phase 2 |
| `phase1_status`, `phase2_status` | `add` / `verify` exit codes |
| `rss_mib` | the measured figure against REQ-101 criterion 1, re-taken on the real host |

**The ordering invariant (DES-009, amended after RVW-074):**

```
phase1_at  <  deploy_after.started_at  <  deploy_after.finished_at  <  phase2_at
```

A `verify` that runs before the replacement container exists answers from the container being replaced — it
passes with zero survival and deletes the marker, leaving a record that looks identical to a real one. Coolify
keeps the old container serving until the new one passes health (`Waiting 5 seconds for the proxy to send
traffic`), so the window is real, not hypothetical. `redeploy_at` alone cannot exclude it: the two ends of the
interval must be observed, which is why both phases print their own clock and both deployments contribute their
log window.

**The attribution rule (DES-009):** a `verify` PASS with no `image_before ≠ image_after` is **not evidence** that
data survived a redeploy. It is evidence that data survived *nothing*. A record whose phase timestamps do not
satisfy the ordering invariant is likewise **rejected rather than downgraded** — and since RVW-075 that is
enforced by **TST-038** (`tests/test_deploy_record.py`), not by prose.

**Why a container change as well as an image change.** A restart keeps the container's writable layer; only a new container
tests the mount. Sprint 3's negative control proved this: with no volume, a `docker restart` still kept the data.
Without container ids, "redeploy" could silently mean "restart", which is the failure the check exists to rule out.

## Interface contracts

**TST-033** (unchanged from DEC-007, restated here because it is what the record is built from):

```
PUBLIC_URL=https://…      tests/e2e/deploy_check.sh add     → prints MARKER_ID=… and MARKER=…
                                                             exit 0 only after HTTPS 200 + the sample titles
PUBLIC_URL=https://… MARKER_ID=… MARKER=…  …/verify          → exit 0 only if that exact marker is still there
PUBLIC_URL=https://… MARKER_ID=… MARKER=…  …/clean           → removes an abandoned marker (identity-checked)
```

The script is phase-pure: it reads nothing from the previous phase except what the operator passes. The **record**
is the operator's job, which is why the fields above are a contract and not a script feature — the script cannot
know the image ids, and Coolify can.

## Shared state

| Name | Scope | Mechanism | Rationale |
|---|---|---|---|
| the marker row | the public instance, phase 1 → 2 | a row in `/data/recipebox.db` titled `GSE probe <ts>` | the only object that can prove persistence; deleted by phase 2 after an identity check |
| the deploy record | the sprint TCP | a Markdown table in `test-reports/deploy-*.md` | the fields above, filled by the operator during `/gse:deploy` |

No application state is added.

## Design decisions

**DES-009 — A deploy is evidenced by before/after identifiers, not by a PASS alone.**
Consequences: a deploy that cannot produce image ids (manual `docker cp`, a host without a registry) cannot claim
REQ-103 until it can — the requirement waits rather than being credited. Traces: REQ-103, DEC-011.

**DES-010 — The deploy record lives in the sprint's TCP, not in `deploy_check.sh`.**
The script stays phase-pure and portable; the evidence contract lives where a reviewer reads it. Consequence: the
operator can produce a passing phase 2 and still fail the requirement by not filling the record — which is the
intended pressure. Traces: REQ-103, DEC-007.

## Security notes

Design-level pass, run **inline** (the delta is a record format and a re-run of an existing script):

| Concern | Note |
|---|---|
| The check writes to a public, unauthenticated instance | accepted: sample data only; identity-checked delete; a failed run cleans its own marker |
| Credentials introduced | none in the app. `/gse:deploy` needs a Hetzner token and possibly a Coolify token — those stay in the operator's environment, never in the repo, and the record above stores **no secret**, only image and container ids |
| Wrong-target risk | unchanged from sprint 4: HTTPS-only and globally-routable-only, whitelisted |
| Evidence leakage | image digests and container ids are not secrets; the public URL is public by definition |

## Inform-tier decisions

- The record is a Markdown table inside the TCP, not a new YAML artefact — one place for a reviewer to read.
- `rss_mib` is re-taken on the real host rather than reusing the 38.62 MiB from the x86_64 container: the figure
  that matters for REQ-101 c1 is the one measured where it runs.

## Applied on the shared instance (DEC-012)

The first deploy exposed two gaps that the design of DES-009 did not cover, because both are properties of the
*host*, not of the record:

| Gap | Consequence if left | Applied |
|---|---|---|
| no persistent storage at `/data` | the database lived in the container's writable layer; the first redeploy would erase it — and reseed an empty one, so the instance would look healthy while having lost everything | a persistent volume, `mount_path: /data`, `host_path: null` |
| no post-deployment step | nothing seeded the instance (`seed.py` is an operator command; Coolify has no `docker exec`), so the page served `No recipes yet.` | `post_deployment_command`: `python -m seed` plus a `GSE-ARCH` / `GSE-MEM` probe |

The probe is part of the contract, not a convenience: without it, REQ-101 criterion 2 ("builds on the ARM64
server") has no observation on the host that serves, and criterion 1's figure is x86_64's. Both facts now appear
in every deployment log **from the one that first ran the probe onward** — `GSE-ARCH aarch64 Linux`, `VmRSS 53376 kB`.
The deploy that created the app predates it (RVW-079).

**Scope limit, stated because it is easy to overclaim:** this makes *one* redeploy pair attributable (TCP-011).
It does not evidence survival across a recreation of the storage, and the settings live in Coolify with nothing
in the repository enforcing them.
