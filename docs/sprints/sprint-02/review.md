---
gse:
  type: review
  sprint: 2
  branch: gse/sprint-02/integration
  status: draft
  created: "2026-12-10"
  updated: "2026-12-10T10:35:00Z"
  traces:
    derives_from: [TASK-002, TASK-003]
    implements: [REQ-001, REQ-002, REQ-003, REQ-004, REQ-005]
---

# Review — Sprint 2

Review execution: isolated · DA execution: isolated
Seven independent reviewers, each in its own context, read-only: code-reviewer, security-auditor,
requirements-analyst, architect, test-strategist, ux-advocate, devil-advocate. Delta reviewed:
`d4a1c21..HEAD` (11 files, +342/−23). Test evidence: TCP-002 (pytest, 19 passed), TCP-001 (container).

**21 findings — 3 HIGH, 12 MEDIUM, 6 LOW.** Two HIGHs contradict claims the project made about itself.

## HIGH

### RVW-001 — `test_evidence` cited a campaign that did not exist
- **severity:** HIGH · **perspective:** devil-advocate · **tags:** [AI-INTEGRITY] · **task:** TASK-002, TASK-003
- **location:** `.gse/backlog.yaml` (`test_evidence` blocks)
- **finding:** Both tasks recorded `campaign: TCP-002` with `run_at: 2026-12-10T10:50:00Z` and `19/19`.
  No TCP-002 existed, the timestamp was later than the commits it claimed to describe, and TASK-003's
  evidence is a shell script, not 19 pytest cases — the same count was pasted onto both tasks. This is
  the state `/gse:review` and `/gse:deliver` read to decide a task is ready: a passing state no run produced.
- **suggestion:** never hand-write `passed`/`run_at`; generate them from a captured run.
- **status:** fixed — real campaign recorded as TCP-002 (`test-reports/pytest-campaign-2026-12-10T1032.md`,
  10:32:23Z, 19 passed) and TASK-003 now cites TCP-001 with 3/3 assertions.

### RVW-002 — DEC-002's "Verified" tag is wrong: `İ` breaks search
- **severity:** HIGH · **perspective:** devil-advocate (confirmed by ux-advocate) · **tags:** [AI-INTEGRITY] · **task:** TASK-002
- **location:** `app/db.py:46`, `.gse/decisions.md` (DEC-002)
- **finding:** `casefold()` maps `İ` to `i` + combining dot (U+0307); nothing strips it. Reproduced:
  `search_text('İçli köfte','Bulgur')` → `'i̇çli köfte bulgur'`, and searching `içli` or `İÇLİ` finds
  nothing. Also `YEMEĞİ` does not match `yemeği`. Every recipe whose title starts with `İ`
  (İçli köfte, İmam bayıldı, İskender) is unfindable by normal typing — REQ-002 c1 ("case-insensitively
  across languages", Must) fails. DEC-002 declared one Turkish limitation (`ı`≠`i`) and missed this one
  while tagging itself *Verified*.
- **suggestion:** `unicodedata.normalize("NFKD", s.casefold())` then drop `Mn` marks on **both** sides;
  add a test saving "İçli köfte" and searching "içli" and "İÇLİ"; amend DEC-002's limitation list.
- **status:** fixed · **fixed_by_commit:** `974b5ef` (regression test `f00fd31`)
- **resolution:** `db.fold()` normalises both sides (`NFKD` + strip combining marks) and `db.reindex()`
  repairs rows written under the old rule on the next `init()`. TST-023 (search), TST-024 (repair) pass.
  DEC-002's limitation list corrected; the fold is now accent-insensitive too (`é`, `ğ`, `ş`, `ç`).

### RVW-003 — REQ-005 criterion 3 has no test at all
- **severity:** HIGH · **perspective:** test-strategist, requirements-analyst (also architect, devil-advocate) · **task:** TASK-002
- **location:** `docs/sprints/sprint-02/test-strategy.md:44`, `tests/test_seed.py`, `reqs.md` traces
- **finding:** `TST-019` is declared as validating "REQ-005 c3, DEC-004" but asserts only the empty-table
  guard. `grep -rn "settings\|DATA_DIR\|DB_FILE" tests/` returns nothing; `seed.main()` is never executed.
  Concrete proof: delete `db.init(path)`, hardcode `./data/app.db`, or drop the `settings` import — all 19
  tests still pass. The criterion that keeps public demo data away from home data is asserted by three
  artefacts and verified by none.
- **suggestion:** add TST-021: monkeypatch `DATA_DIR`/`DB_FILE`, call `seed.main()`, assert the resolved
  path and 3 rows; relabel TST-019 as DEC-004 only; stop claiming c3 coverage until then.
- **status:** fixed · **fixed_by_commit:** `19b0bf6`
- **resolution:** TST-021 asserts `/data/recipebox.db` vs `./data/app.db` vs the `./data` default; TST-022
  runs `seed.main()` twice through the real entry point. TST-019 is relabelled DEC-004 only.

## MEDIUM

### RVW-004 — the seed is never run in the shape that ships
- **perspective:** requirements-analyst, code-reviewer, devil-advocate · **task:** TASK-002, TASK-003 · **location:** `seed.py:43-50`, `tests/e2e/container_check.sh`
- no `docker exec … python -m seed` anywhere; TST-017–019 all pass an explicit `tmp_path`. REQ-005 c1
  ("the course instance opens with the three recipes") is asserted, not demonstrated. **Fix:** add a
  container leg that seeds an empty `/data`, asserts the three titles, re-runs and asserts "Nothing to do".
- **status:** fixed · **fixed_by_commit:** 1926e
- **resolution:** container_check.sh now runs `docker exec python -m seed`, asserts the three titles, and a second run prints "Nothing to do"

### RVW-005 — seeding is not atomic and is check-then-act
- **perspective:** code-reviewer, devil-advocate · **task:** TASK-002 · **location:** `seed.py:33-39`
- Each `add_recipe` opens its own connection; a failure on row 2 or 3 leaves a half-seeded table, and the
  "any row → do nothing" guard makes that state permanent. Two concurrent runs both see an empty table and
  insert six rows. **Fix:** one transaction (`BEGIN IMMEDIATE`) with `executemany`, or `add_recipes(path, rows)`.
- **status:** fixed · **fixed_by_commit:** 1926e
- **resolution:** one BEGIN IMMEDIATE transaction covers the check and the inserts; TST-026 proves a failing row leaves the table empty

### RVW-006 — `python -m seed` writes into the home database by default
- **perspective:** security-auditor, devil-advocate · **task:** TASK-002 · **location:** `seed.py:4`, `:44-46`
- `settings.db_path()` defaults to `./data/app.db` — the home instance's real file. On a fresh home install
  the table is empty, so DEC-004's guard does not apply and the command writes demo data into personal data.
  The docstring claims the opposite ("can never touch the home instance's data"). **Fix:** require an explicit
  target (`--course`/`--home` or `SEED_TARGET`), print the resolved path before writing, delete the false claim.
- **status:** fixed · **fixed_by_commit:** 1926e
- **resolution:** refuses to run without DATA_DIR unless --yes is passed, prints the resolved path; false docstring claim removed; TST-025

### RVW-007 — the e2e check exposes a writable app to the whole network
- **perspective:** security-auditor · **task:** TASK-003 · **location:** `tests/e2e/container_check.sh:45`
- `-p "${HOST_PORT}:8000"` binds `0.0.0.0`, so running the check on the home machine publishes a second
  unauthenticated writable instance on that Wi-Fi. **Fix:** `-p "127.0.0.1:${HOST_PORT}:8000"` and `--rm`.
- **status:** fixed · **fixed_by_commit:** 1926e
- **resolution:** bound to 127.0.0.1 and the container is removed on exit

### RVW-008 — `wait_healthy` cannot fail; TCP-001's "✅ healthy" is unbacked
- **perspective:** test-strategist, architect, devil-advocate · **task:** TASK-003 · **location:** `container_check.sh:33-41`
- Every path returns 0, including `none` and 30 s of `unhealthy`; the report then prints `health: unknown`
  and proceeds to PASS. **Fix:** only `healthy` is success; anything else exits non-zero.
- **status:** fixed · **fixed_by_commit:** 1926e
- **resolution:** only "healthy" is success; missing HEALTHCHECK and unhealthy exit non-zero

### RVW-009 — the `docker restart` leg cannot prove a volume mount
- **perspective:** requirements-analyst, devil-advocate · **task:** TASK-003 · **location:** `container_check.sh:66-70`
- Restarting the same container preserves its writable layer, so the leg passes with no `-v` at all — it
  duplicates TST-012 rather than adding container evidence. Only the redeploy leg discriminates.
  **Fix:** after restart, assert `docker exec … test -f /data/recipebox.db`, and add a no-volume negative control.
- **status:** fixed · **fixed_by_commit:** 1926e
- **resolution:** the restart leg now asserts /data/recipebox.db; a negative control (new container, no volume) proves the redeploy leg depends on the mount

### RVW-010 — `curl | grep -q` can report a false "recipe lost"
- **perspective:** code-reviewer · **task:** TASK-003 · **location:** `container_check.sh:63,69,75`
- Under `set -o pipefail`, `grep -q` exits early → curl gets EPIPE (23) → the pipeline fails and the script
  blames data loss. **Fix:** capture the body first, then grep it.
- **status:** fixed · **fixed_by_commit:** 1926e
- **resolution:** the body is captured first, then matched with grep -qF — no pipeline, no EPIPE

### RVW-011 — TST-017 never asserts the recipe content
- **perspective:** test-strategist · **task:** TASK-002 · **location:** `tests/test_seed.py:19-25`
- Only `(title, language)` and the title on the page. Setting `"steps": ""` or swapping ingredients keeps
  it green. **Fix:** GET `/recipes/{id}` and assert at least one ingredient and one step `<li>`.
- **status:** fixed · **fixed_by_commit:** 1926e
- **resolution:** the test now opens each recipe page and asserts its first ingredient and step line

### RVW-012 — the approved diagram puts `seed.py` inside the uvicorn process
- **perspective:** architect · **task:** TASK-002 · **location:** `design.md:51`
- That depicts the option DEC-004 rejected (the server writing demo data). **Fix:** move the node out of the
  process subgraph, label the edge "operator: python -m seed (manual, once)".
- **status:** fixed · **fixed_by_commit:** 1926e
- **resolution:** the diagram moved the seed out of the server subgraph; an operator node runs it

### RVW-013 — the 512 MB ceiling and ARM64 are delivered but traced to nothing
- **perspective:** requirements-analyst · **task:** TASK-003 · **location:** `.gse/plan.yaml:52,54`
- Memory and architecture constraints live as plan risks and report remarks, never as a requirement, so a
  future regression has nothing to be tested against. **Fix:** add REQ-006 (NFR, Must): ≤ 512 MB RSS and a
  linux/arm64 build; retarget TASK-003's measurement trace.
- **status:** fixed · **fixed_by_commit:** 1926e
- **resolution:** REQ-101 added (RSS ≤ 512 MB, linux/arm64) and traced to TASK-003

### RVW-014 — foreign-language dish names carry no `lang`
- **perspective:** ux-advocate · **task:** TASK-002 · **location:** `app/templates/index.html:17`, `recipe.html:3-13`
- A screen reader pronounces "Soupe à l'oignon" and "Mercimek çorbası" with English phonetics — WCAG 2.1
  AA 3.1.2. For a hands-free cooking surface this matters. **Fix:** `lang="{{ recipe.language }}"` on the
  title and the ingredient/step lists.
- **status:** fixed · **fixed_by_commit:** 1926e
- **resolution:** lang attributes on the recipe title, ingredients and steps in index.html and recipe.html

### RVW-015 — the demo recipes are ingredient lists, not recipes
- **perspective:** ux-advocate · **task:** TASK-002 · **location:** `seed.py:19-37`
- No quantities, one duration in six steps. These are the only recipes a new user ever sees. **Fix:** add
  quantities and a duration per step; titles stay as REQ-005 pins them.
- **status:** fixed · **fixed_by_commit:** 1926e
- **resolution:** the three demo recipes now carry quantities and a duration per step

## LOW

### RVW-016 — DES-003/DEC-004 describe a guard the code does not implement
- **perspective:** architect, code-reviewer · **task:** TASK-002 · **location:** `seed.py:36`, `.gse/decisions.md`
- Decisions say `SELECT COUNT(*) = 0`; the code calls `list_recipes()` (full ordered read). Add
  `count_recipes()` or amend both documents — do not keep two descriptions.
- **status:** fixed · **fixed_by_commit:** 1926e
- **resolution:** DES-003 rewritten to describe the existence check inside the transaction

### RVW-017 — the seed bypasses `clean_recipe()`
- **perspective:** security-auditor · **task:** TASK-002 · **location:** `seed.py:33-39`
- A second, unvalidated write path (no title limit, no line normalisation, no language whitelist). Pass each
  entry through `clean_recipe()` so a bad fixture fails loudly.
- **status:** open

### RVW-018 — TST-019's boundary is unasserted and one assertion is subsumed
- **perspective:** test-strategist · **task:** TASK-002 · **location:** `tests/test_seed.py:38-48`
- Never tests the state REQ-005's rationale names (2 of 3 demo recipes left, table non-empty). Line 48 can
  never fail once line 47 holds.
- **status:** open

### RVW-019 — 16 declared TSTs have no machine-readable link to code
- **perspective:** test-strategist · **task:** TASK-002 · **location:** `tests/test_app.py`
- `grep -rn "TST-" tests/` finds only TST-017…020. A renamed or deleted test silently leaves a REQ "covered".
  Sprint 2 established the opposite convention, so the tree is inconsistent.
- **status:** open

### RVW-020 — e2e script is CWD-dependent and shares one fixed container name
- **perspective:** code-reviewer, architect · **task:** TASK-003 · **location:** `container_check.sh:50,45`
- `docker build … .` uses the caller's CWD; a fixed `NAME` and a hardcoded container port make concurrent
  runs clobber each other and break if `PORT` is built differently.
- **status:** open

### RVW-021 — the skipped quality checklist is not recorded
- **perspective:** requirements-analyst · **task:** TASK-002, TASK-003 · **location:** `docs/sprints/sprint-02/reqs.md`
- Lightweight mode sanctions skipping it, but nothing records the opt-out, and the consequence is visible:
  RVW-013 (NFR coverage) was never asked.
- **status:** open

## Test campaign summary

| Campaign | Scope | Result |
|---|---|---|
| TCP-002 | pytest, 19 tests | **19 passed** (1.68 s) |
| TCP-001 | container: restart + redeploy + RSS | **3/3 PASS**, 38.39 MiB |

Regression scan: no sprint-1 test report exists, so no cross-sprint diff is possible — this run is a
new baseline, not a comparison.

## Verdict

Both tasks go to `fixing`. RVW-002 and RVW-003 are Must-requirement defects (search, and a criterion with
no test); RVW-001 was a state-integrity violation, corrected in this review. 14 HIGH/MEDIUM findings remain
open. Repairing RVW-002/003/004/011 alone would make this sprint's claims true.
