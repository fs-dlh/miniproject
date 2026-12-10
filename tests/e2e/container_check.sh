#!/usr/bin/env bash
# TST-020 — REQ-003 criteria 4-5: the container keeps its data across a restart and a redeploy
# TASK-003 — build the image, run it on a mounted /data, verify, and record its memory.
#
#   tests/e2e/container_check.sh          # build, run, verify, measure (needs docker)
#
# Exits non-zero on the first failed check. The volume is a throwaway temp directory, so this
# never touches ./data or /data.
set -euo pipefail

IMAGE="${IMAGE:-recipebox:check}"
NAME="recipebox-check"
HOST_PORT="${HOST_PORT:-8099}"
VOLUME="$(mktemp -d)"
BASE="http://127.0.0.1:${HOST_PORT}"

cleanup() {
  docker rm -f "$NAME" >/dev/null 2>&1 || true
  rm -rf "$VOLUME"
}
trap cleanup EXIT

wait_ready() {
  for _ in $(seq 1 40); do
    if curl -fsS -o /dev/null "$BASE/" 2>/dev/null; then return 0; fi
    sleep 1
  done
  echo "FAIL: $BASE/ never answered 200"
  docker logs "$NAME" 2>&1 | tail -20
  exit 1
}

wait_healthy() {
  # the image's HEALTHCHECK has start-period 10s; poll instead of sampling once
  for _ in $(seq 1 30); do
    status="$(docker inspect --format '{{.State.Health.Status}}' "$NAME" 2>/dev/null || echo none)"
    if [ "$status" = "healthy" ] || [ "$status" = "none" ]; then echo "$status"; return 0; fi
    sleep 1
  done
  echo "unknown"
}

run_container() {
  docker rm -f "$NAME" >/dev/null 2>&1 || true
  docker run -d --name "$NAME" -p "${HOST_PORT}:8000" -v "${VOLUME}:/data" "$IMAGE" >/dev/null
  wait_ready
}

echo "== build =="
docker build -q -t "$IMAGE" . >/dev/null
echo "image size: $(docker image inspect "$IMAGE" --format '{{.Size}}') bytes"

echo "== run =="
run_container
echo "health: $(wait_healthy)"

echo "== add a recipe on the container =="
curl -fsS -o /dev/null -X POST "$BASE/recipes" \
  --data-urlencode 'title=Nohut yemeği' \
  --data-urlencode $'ingredients=Nohut\nSoğan\nSalça' \
  --data-urlencode $'steps=Soğanı kavur.\nNohutu ekle ve pişir.' \
  -d language=tr
curl -fsS "$BASE/" | grep -q 'Nohut yemeği' || { echo "FAIL: recipe not visible after adding"; exit 1; }
echo "PASS: recipe visible"

echo "== restart the same container =="
docker restart "$NAME" >/dev/null
wait_ready
curl -fsS "$BASE/" | grep -q 'Nohut yemeği' || { echo "FAIL: recipe lost on restart"; exit 1; }
echo "PASS: survived a restart (REQ-003 criterion 4)"

echo "== redeploy: new container, same /data =="
docker rm -f "$NAME" >/dev/null
run_container
curl -fsS "$BASE/" | grep -q 'Nohut yemeği' || { echo "FAIL: recipe lost on redeploy"; exit 1; }
echo "PASS: survived a redeploy (REQ-003 criterion 5)"

echo "== memory while serving =="
docker stats --no-stream --format 'memory: {{.MemUsage}} ({{.MemPerc}})' "$NAME"

echo "== data on the volume =="
ls -l "$VOLUME"
