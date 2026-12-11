---
gse:
  id: TCP-018
  type: test-campaign
  title: "home level — the static half; the machine half is an operator checklist"
  sprint: 7
  status: done
  created: "2026-12-11"
  author: agent
  traces:
    derives_from: [TASK-004]
    validates: [REQ-006]
---

# TCP-018 — what was verified without the home machine, and what cannot be

**Read this as a partial campaign.** `TST-046…050` observe a machine the agent does not have. Three checks ran;
five do **not** claim to have run, and saying so is the point of the record.

## Ran, with output

| Command | Result |
|---|---|
| `bash -n deploy/home/install.sh` | **pass** — no syntax error |
| `systemd-analyze verify deploy/home/recipebox.service` | unit parses; the only complaint about it is `ExecStart /opt/recipebox/.venv/bin/uvicorn is not executable` — expected, the install script creates it. (Two unrelated `xfs_scrub` warnings come from the host's own units.) |
| `home_check.sh reach --url http://127.0.0.1:8000` | **refused, by design**: *"a check from the machine itself does not prove LAN reachability (REQ-006 c1)"* |
| `home_check.sh data --db /tmp/…/none.db` | **refused**: *"no database at … (REQ-006 c4)"* |

The two refusals matter more than the passes: they are the checks that would let someone certify `REQ-006`
without ever touching the network or her data.

## Did **not** run — the operator half

Each line is a command to run at the machine, in order. None of them can be replaced by a result from elsewhere.

```bash
sudo bash deploy/home/install.sh                       # installs, enables, prints the URL
tests/e2e/home_check.sh reach --url http://<LAN IP>:8000   # FROM HER PHONE or another computer — TST-046
tests/e2e/home_check.sh docker                             # on the machine — TST-047
tests/e2e/home_check.sh data --db /var/lib/recipebox/recipebox.db   # on the machine — TST-049
tests/e2e/home_check.sh rss                                # on the machine — TST-050
tests/e2e/home_check.sh boot-pre && sudo reboot            # then, from another device after it returns:
tests/e2e/home_check.sh boot-post --url http://<LAN IP>:8000        # TST-048
```

## Consequences, stated plainly

- `TASK-004` leaves PRODUCE at `review` with `test_evidence.status: skipped` and this checklist attached. It is
  **not** evidence of a working home instance, and it must not be read as one.
- At DELIVER, `REQ-006` is a `Must` requirement with no passing evidence: the gate will stop, which is the correct
  outcome. The choice there is to run the checklist, deliver partial, or retire the requirement under `DEC-020`.
- The install script **never seeds**. If the database is empty after a first install, that is `REQ-006` c4
  behaving correctly, not a missing step — the demo set is the course instance's, never hers.
- `ProtectHome=yes` in the unit means the service cannot read `/home/*`; everything it needs is under
  `/opt/recipebox` and `/var/lib/recipebox`. If the install ever moves, this directive moves with it.
