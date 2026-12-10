---
gse:
  id: TCP-001
  type: test-campaign
  title: "Container verification — data survives a restart and a redeploy"
  sprint: 2
  status: done
  created: "2026-12-10"
  author: agent
  traces:
    derives_from: [TASK-003]
    validates: [REQ-003, REQ-005, REQ-101]
    implements: [DES-001]
---

# TCP-001 — Container verification (TST-020)

**Re-run on the delivered tree** (`0b9925c`) at 2026-12-10T11:00:55Z. The earlier paste in this file
described the pre-fix script (no seed leg, no negative control) and a wall-clock time mislabelled as UTC —
both corrected after the delivery-integrity pass (`review.md` — delivery findings below).

Closes the acceptance criteria no pytest test can reach: the recipes survive a container restart
(REQ-003 c4) and a redeploy (REQ-003 c5), plus REQ-005 c1 (the seed fills an empty `/data`) and
REQ-101 (RSS under 512 MB).

**Method.** `tests/e2e/container_check.sh` — builds the image, runs it with a throwaway directory at
`/data`, seeds **inside the container**, adds a recipe over HTTP, restarts the container, replaces it
with a new container on the same `/data`, and finally re-runs the same image **without** a volume as a
negative control. Exits non-zero at the first failure.

**Environment.** Docker 29.10.0 (`desktop-linux`), Linux **x86_64**, image `recipebox:check`,
**205,728,592 bytes**. Built with a throwaway `DOCKER_CONFIG` (empty auths) because this machine's
Docker credential helper fails; the project's Dockerfile is untouched.

## Results

| Check | Result |
|---|---|
| `docker build` (tests run inside the build stage) | ✅ built |
| `HEALTHCHECK` on `/` | ✅ **healthy** |
| `docker exec … python -m seed` on an empty `/data` | ✅ seeded 3 into `/data/recipebox.db` |
| second seed run | ✅ "Nothing to do" — idempotent (REQ-005 c1–c2) |
| add "Nohut yemeği" over HTTP | ✅ visible |
| `docker restart` | ✅ survived — **REQ-003 c4** (proves the app, not the mount) |
| new container, same `/data` | ✅ survived — **REQ-003 c5** |
| **negative control**: same image, no volume, new container | ✅ data gone — the redeploy check depends on the mount |
| memory while serving | ✅ **38.62 MiB** (0.12 % of host) — REQ-101 |
| database on the volume | ✅ `/data/recipebox.db`, 12,288 bytes |

## Raw output

```
$ ./tests/e2e/container_check.sh          # HEAD 0b9925c, 2026-12-10T11:00:55Z
image size: 205728592 bytes
== run ==
health: healthy
== seed inside the container (RVW-004: the shape that ships) ==
Seeded 3 demo recipes into /data/recipebox.db
Nothing to do: /data/recipebox.db already holds recipes
PASS: seed fills an empty /data and is idempotent
== add a recipe that is NOT in the demo data ==
== restart the same container ==
PASS: survived a restart (REQ-003 criterion 4 — proves the app restarts with its mount intact;
      a restart alone does NOT prove the mount, see the negative control below)
== redeploy: new container, same /data ==
PASS: survived a redeploy (REQ-003 criterion 5)
== negative control: same image, NO volume, new container (RVW-009) ==
PASS: without /data a new container starts empty (the redeploy check depends on the mount)
== memory while serving ==
memory: 38.62MiB / 30.79GiB (0.12%)
== data on the volume ==
total 12
-rw-r--r-- 1 root root 12288 Dec 10 12:01 recipebox.db
```

## Limits of this evidence

1. **Architecture.** Built on x86_64; the course server builds ARM64. Dependencies are pure Python and
   the base image is multi-arch, but the ARM64 build is unproven until the first deploy (REQ-101).
2. **"Redeploy" is a new container from the same image**, not a Coolify rebuild; `/data` still requires
   `tutor data` once on the course server.
3. **Not under load.** Idle-page memory only, one request at a time.
4. **Manual trigger.** Nothing in CI runs this script; it is run before DELIVER, by hand.
