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
    validates: [REQ-003]
    implements: [DES-001]
---

# TCP-001 — Container verification (TST-020)

Closes the two acceptance criteria of REQ-003 that no pytest test can reach: the recipes must survive a
container restart (criterion 4) and a redeploy (criterion 5).

**Method.** `tests/e2e/container_check.sh` — builds the image from the project `Dockerfile`, runs it with
a throwaway directory mounted at `/data`, adds a recipe over HTTP, restarts the container, then replaces
it with a new container on the same `/data`. Exits non-zero at the first failure.

**Environment.** Docker 29.10.0 (`desktop-linux` context), Linux **x86_64**, image built locally.
Image `recipebox:check`, **205,654,341 bytes** (~196 MiB) on disk.

## Results

| Check | Result |
|---|---|
| `docker build` (tests run inside the build) | ✅ built |
| `GET /` in the container, `HEALTHCHECK` | ✅ **healthy** |
| Add "Nohut yemeği" over HTTP | ✅ visible in the list |
| `docker restart` on the same container | ✅ **survived** — REQ-003 criterion 4 |
| New container, same `/data` (redeploy) | ✅ **survived** — REQ-003 criterion 5 |
| Memory while serving | ✅ **38.39 MiB** (0.12 % of host), 38–43 MiB across three runs |
| Database file on the volume | ✅ `/data/recipebox.db`, 12,288 bytes |

Memory is measured on an idle page. The course ceiling is 512 MB; the app sits an order of magnitude
below it, so load would have to multiply usage thirteenfold to reach the limit.

## Raw output

```
== build ==
image size: 205654341 bytes
== run ==
health: healthy
== add a recipe on the container ==
PASS: recipe visible
== restart the same container ==
PASS: survived a restart (REQ-003 criterion 4)
== redeploy: new container, same /data ==
PASS: survived a redeploy (REQ-003 criterion 5)
== memory while serving ==
memory: 38.39MiB / 30.79GiB (0.12%)
== data on the volume ==
total 12
-rw-r--r-- 1 root root 12288 Dec 10 11:24 recipebox.db
```

## Limits of this evidence (stated, not hidden)

1. **Architecture.** Built on x86_64. The course server builds ARM64. The Dockerfile is
   architecture-agnostic (`python:3.12-slim` is multi-arch; every dependency is pure Python or ships
   ARM64 wheels), but the ARM64 build itself is unproven until the first deploy.
2. **"Redeploy" here is a new container from the same image**, not a Coolify rebuild from a newer commit.
   The mechanism that protects the data is identical (`/data` is a volume), but the course server also
   requires `~/ai4se/ai4se-kit/tutor data` to be run once before `/data` persists across deployments.
3. **Docker credential workaround.** This machine's Docker Desktop credential helper fails
   (`credsStore: desktop`, gpg decryption cancelled), so the build ran with a throwaway `DOCKER_CONFIG`
   pointing at an empty config to allow anonymous pulls. The project's Dockerfile is untouched; nothing in
   this repository depends on that workaround.
4. **Not under load.** One request at a time; no concurrency measured.
