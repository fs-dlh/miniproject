---
gse:
  id: TCP-008
  type: test-campaign
  title: "Container gate after the policy-test fix — build, persistence, RSS"
  sprint: 3
  status: done
  created: "2026-12-10"
  author: agent
  traces:
    derives_from: [TASK-005, TASK-007]
    validates: [REQ-003, REQ-101, REQ-102]
---

# TCP-008 — container gate, post-fix

The sprint-3 delivery-integrity pass found that `TST-027` read `.gse/config.yaml`, which `.dockerignore`
excludes — so the image build would have failed at collection while the host suite stayed green. The floor
moved to `pyproject.toml → [tool.gse] coverage_floor`, and this campaign proves the image builds and
serves.

**When:** 2026-12-10T13:22:00Z · HEAD `c3c1e02` + the policy fix · Docker 29.10.0, x86_64

## 1. `docker build`

```
$ docker build -q -t recipebox:check .
sha256:6b0c9e8a2a22afe7d85fc23f7692cac961b024c3ded26e94cd8408bf00b297f1
build exit: 0
```

The build stage runs `TEST_CMD` = `uv run --frozen pytest -q --cov-fail-under=87`, i.e. the 27 pytest tests
**including the two policy tests**, inside the image. Before the fix this step failed with
`FileNotFoundError: /app/.gse/config.yaml`.

## 2. `tests/e2e/container_check.sh`

```
PASS: seed fills an empty /data and is idempotent
PASS: survived a restart (REQ-003 criterion 4 ...)
PASS: survived a redeploy (REQ-003 criterion 5)
PASS: without /data a new container starts empty (the redeploy check depends on the mount)
PASS: RSS 38.62 MiB is within the 512 MiB ceiling (REQ-101 criterion 1)
```

## What this changes about the sprint's evidence

TCP-007 declared the container level "covered by TCP-006/TCP-001" — both of which predate `tests/test_policy.py`.
That claim was wrong: the code being merged had never been built. This campaign is the first build of it,
and it exists because an independent pass read `.dockerignore` instead of trusting the table.
