---
gse:
  type: test
  sprint: 6
  branch: gse/sprint-06/integration
  status: seeded
  carried_from: 5
  created: "2026-12-11"
  updated: "2026-12-11T08:50:08Z"
  traces:
    derives_from: [PLN-004]
    implements: [REQ-102, REQ-103]
---

# Test Strategy — Sprint 6 (seeded from sprint 5)

> **Two sections only** — `## Test Strategy` and `## Test Data`, carried by `/gse:compound` Step 4.5.
> TST definitions stay in the sprint that wrote them: sprint 5 added **TST-038** (the deploy record is checked,
> not trusted), **TST-039** (the public write path has a bound) and **TST-040** (a cross-site page cannot change
> the instance) — their specifications, and the reason for each, are in
> `docs/sprints/sprint-05/test-strategy.md`. The first activity that edits this file sets `status: draft`.

## Test Strategy

Carried from sprint 5. Four levels, each because a cheaper one cannot observe the claim.

| Level | Harness | What it proves | Where it runs |
|---|---|---|---|
| integration | pytest + `TestClient` | routes, data layer, seed, **policy** rules (incl. TST-038/039/040) | `uv run pytest` — and in the image build, except the three policy tests that read `docs/` |
| e2e container | `tests/e2e/container_check.sh` | data survives restart/redeploy, seed in the shipped shape, RSS ≤ 512 MB | manually, before DELIVER |
| e2e visual | `tests/visual/run.sh` | 44 px targets, no horizontal scroll, readability, language switch | manually, before DELIVER |
| deploy | `tests/e2e/deploy_check.sh` | the **public, remote** instance answers over HTTPS and keeps a recipe across a redeploy | manually, in two phases, after the deploy |

- **Rationale:** each rung exists because a cheaper one cannot observe the claim. The container check speaks
  plain HTTP to `127.0.0.1`; the deploy check is the only thing that sees an HTTPS origin and a remote host.
  The visual suite cannot run in the image build (no browser), and the deploy check cannot run before a
  deploy exists — so three of the four rungs are operator-triggered by design, and each leaves a TCP.
- **Alternative considered:** folding the deploy assertions into `container_check.sh` behind a `--base` flag.
  Rejected: one script would then need to know about volumes *and* remote TLS, and its failure messages would
  stop being specific ("recipe lost" vs "HTTPS not served"). Two scripts with one job each fail better.
- **Revisit when:** the deploy check needs an API token to trigger the redeploy itself (DEC-007's trigger), or
  a fourth rung appears — at which point the manual gates should become one `make verify` entry point.
- **Tests that do not run in the image build, and why:** `TST-037` and `TST-038` read `docs/`, which
  `.dockerignore` excludes; the visual module needs a browser and its dependency group. **TST-038 is the
  enforcer of a DELIVER contract, so it must run in DELIVER's suite — that is a declared dependency, not an
  accident of what the image excludes.** If a future gate relies on the image alone for that contract, the
  contract is unenforced.
- **CI — corrected at carry-over (RVW-099, open, LOW).** The image build runs `TEST_CMD` verbatim —
  `uv run --frozen pytest -q --cov-fail-under=87`. The sprint-5 strategy stated `90.83 %` and "31 passed,
  1 skipped"; both were stale (90.83 % was sprint 4's pre-`eef3c6d` figure). Measured: at `73aba33` the tree is
  **243/24 = 90.12 %** locally and in all three Coolify builds; the image at that commit collects 32 and
  reports **30 passed, 2 skipped**, and at `85f38dd` (TCP-013) **34 passed, 3 skipped** — one skip per test that
  reads `docs/` plus the visual module. Locally the same command collects 99, selects 31 and deselects **68**
  by the project's own `-m 'not visual'` (DEC-008); a deselected test is not a pass (RVW-078). Everything else
  is manual and named in the release notes.

## Test Data

Each pytest test builds its own database in `tmp_path`. The container and visual suites use throwaway
directories and browsers; neither touches `./data`. The deploy check writes exactly one recipe to the **public**
instance and removes it with `clean` after the evidence is recorded — the only test in the project that touches
a real, shared database, which is why it carries a marker title (with a nonce), refuses a host it was not told
to expect, and no longer deletes what it just verified (DEC-016).
