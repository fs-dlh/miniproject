---
gse:
  type: design
  sprint: 4
  branch: gse/sprint-04/integration
  status: approved
  carried_from: 3
  created: "2026-12-10"
  updated: "2026-12-10T15:05:00Z"
  traces:
    derives_from: [PLN-003, TASK-010, TASK-006]
    implements: [REQ-101, REQ-102, REQ-103]
    decided_by: [DEC-005, DEC-007]
  provenance:
    note: "Sprint 4 adds one component to the carried overview (docs/sprints/sprint-03/design.md, itself the carried copy of sprint 2). Architecture, data model, routes and shared state are unchanged by this sprint."
---

# Design — Sprint 4

## What this sprint adds

Nothing to the app. Two things to the **evidence layer**, because REQ-103 and REQ-102 c1 each need a
verifier that does not exist yet:

| New component | Serves | Why it cannot borrow an existing one |
|---|---|---|
| `tests/e2e/deploy_check.sh` (TST-033) | REQ-103 | `container_check.sh` speaks plain HTTP to `127.0.0.1`; it can never see an HTTPS origin or a remote host |
| `tests/test_policy.py::TST-034` | REQ-102 c1 | no existing test parses declared TST ids and greps the tree |

## Component: the deploy check

```
tests/e2e/deploy_check.sh           # phase 1: assert + add a marker, print the marker id
tests/e2e/deploy_check.sh verify    # phase 2: assert the marker survived, then delete it
```

**Interface contract**

| | |
|---|---|
| Input | `PUBLIC_URL` (required), `MARKER_ID` (phase 2 only), `EXPECTED_TITLES` (default: the three demo recipes) |
| Phase 1 | `GET $PUBLIC_URL/` over **HTTPS**, 200; the three sample titles present; `POST /recipes` with title `GSE probe <UTC timestamp>`; prints `MARKER_ID=<id>` |
| Phase 2 | `GET /recipes/$MARKER_ID` is 200 and its title still starts with `GSE probe`; then `POST /recipes/$MARKER_ID/delete`; asserts the marker is gone |
| Exit | non-zero on the first failed assertion, with the URL, the expected and the actual status |
| Side effects | creates then deletes exactly one recipe whose title starts with `GSE probe`; nothing else on the instance is touched |

**Refusals (both phases, before any request).** The script aborts if the URL is not `https://`, or if the
host resolves to a loopback or RFC1918 address — the course check must never be pointed at the home
instance by a mistyped variable. This is the same class of guard as `-p 127.0.0.1` in the container check.

**Why two phases.** The redeploy between them is an operator action (`/gse:deploy --redeploy` or a Coolify
rebuild). Automating it needs a Coolify API token — a secret this project does not hold and does not need
for one check per delivery. The split makes the dependency explicit instead of hiding it in a poll loop.

## Shared state

| Name | Scope | Mechanism | Rationale |
|---|---|---|---|
| the marker recipe | course instance, phase 2 | a row in `/data/recipebox.db`, titled `GSE probe <ts>` | it is the only way to prove data survived a redeploy; it is deleted by phase 2 so the public demo keeps only sample data |
| `PUBLIC_URL` | both phases, the operator | environment variable, never a file | the check must be runnable against the course URL and (deliberately) nowhere else |

No application state is added. The app remains stateless apart from its database and the `lang` cookie.

## Design decisions

**DES-006 — The deploy check is a two-phase operator script, and it refuses private hosts.**
Consequences: a delivery cannot claim REQ-103 on a single command; the redeploy is visible in the record.
Traces: REQ-103, DEC-007.

**DES-007 — TST-034 is a policy test that parses documents, not a test of the app.**
It reads every `test-strategy.md` for `### TST-NNN`, extracts the ids, and asserts each appears literally
under `tests/`. Consequences: it runs in the image build (it needs only the repo, no network), and it would
have failed on the day it was written — TST-001…016 are still missing, which is exactly what TASK-006 fixes.
Traces: REQ-102 c1, RVW-019.

## Security notes

Design-level pass, run **inline** (the delta is one shell script and one policy test):

| Concern | Note |
|---|---|
| The probe writes to a **public, unauthenticated** instance | accepted: sample data only; the marker is deleted in phase 2, and its title makes it obvious in the UI if a phase aborts |
| Secrets | none. `PUBLIC_URL` is public by definition; no API token is introduced (the alternative was rejected in DEC-007) |
| Wrong-target risk | guarded: HTTPS-only and private-address refusal, both before the first request |
| Data leak between instances | impossible by construction — the script never reads the home instance, and the guard refuses its address |

## Inform-tier decisions

- The marker title format (`GSE probe <ISO timestamp>`) rather than a fixed string, so two runs cannot collide.
- Phase 2 deletes the marker even when its assertion fails (cleanup before exit), so a broken check does not
  leave debris in the demo.
- TST-034 is a policy test (level `policy`), not an integration test: it needs no server.
