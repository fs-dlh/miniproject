#!/usr/bin/env bash
# TST-020 — REQ-003 criteria 4-5: the container keeps its data across a restart and a redeploy
# TASK-003 — build the image, run it on a mounted /data, verify, and record its memory.
#
#   tests/e2e/container_check.sh          # build, run, verify, measure (needs docker)
#
# Exits non-zero on the first failed check. Everything it writes lives in a throwaway temp directory
# or a throwaway container; it never touches ./data or the home instance.
set -euo pipefail

IMAGE="${IMAGE:-recipebox:check}"
NAME="recipebox-check-$$"          # per-run name: two concurrent runs cannot clobber each other
NEG="recipebox-neg-$$"
HOST_PORT="${HOST_PORT:-8099}"
NEG_PORT="${NEG_PORT:-8098}"
CONTAINER_PORT="${CONTAINER_PORT:-8000}"   # the port the image listens on (Dockerfile ARG PORT)
VOLUME="$(mktemp -d)"
BASE="http://127.0.0.1:${HOST_PORT}"
NEG_BASE="http://127.0.0.1:${NEG_PORT}"

cd "$(git rev-parse --show-toplevel 2>/dev/null || { cd "$(dirname "$0")/../.." && pwd; })"

fail() { echo "FAIL: $*" >&2; exit 1; }

cleanup() {
  docker rm -f "$NAME" "$NEG" >/dev/null 2>&1 || true
  rm -rf "$VOLUME"
}
trap cleanup EXIT

wait_ready() {  # $1 = base url
  for _ in $(seq 1 40); do
    curl -fsS -o /dev/null "$1/" 2>/dev/null && return 0
    sleep 1
  done
  fail "$1/ never answered 200 (last 20 log lines follow)"$'\n'"$(docker logs "$NAME" 2>&1 | tail -20)"
}

wait_healthy() {
  for _ in $(seq 1 30); do
    case "$(docker inspect --format '{{.State.Health.Status}}' "$NAME" 2>/dev/null || echo missing)" in
      healthy) return 0 ;;
      starting) sleep 1 ;;
      missing) fail "the image declares no HEALTHCHECK — the deployment contract requires one" ;;
      *) fail "container health is $(docker inspect --format '{{.State.Health.Status}}' "$NAME")" ;;
    esac
  done
  fail "health never became healthy within 30s"
}

expect_on_page() {  # $1 = base url, $2 = text, $3 = what it proves
  local page
  page="$(curl -fsS "$1/")" || fail "GET $1/ failed"
  grep -qF -- "$2" <<<"$page" || fail "$2 missing — $3"
}

run_container() {
  docker rm -f "$NAME" >/dev/null 2>&1 || true
  docker run -d --name "$NAME" -p "127.0.0.1:${HOST_PORT}:${CONTAINER_PORT}" \
    -v "${VOLUME}:/data" "$IMAGE" >/dev/null
  wait_ready "$BASE"
  wait_healthy
}

echo "== build =="
docker build -q -t "$IMAGE" . >/dev/null
echo "image size: $(docker image inspect "$IMAGE" --format '{{.Size}}') bytes"

echo "== run =="
run_container
echo "health: healthy"

echo "== seed inside the container (RVW-004: the shape that ships) =="
docker exec "$NAME" python -m seed | tee /tmp/recipebox-seed.log
grep -q "Seeded 3 demo recipes" /tmp/recipebox-seed.log || fail "the seed did not insert the demo recipes"
for title in "Pancakes" "Soupe à l" "Mercimek çorbası"; do
  expect_on_page "$BASE" "$title" "seeded recipe not on the page"
done
docker exec "$NAME" python -m seed | tee /tmp/recipebox-seed2.log
grep -q "Nothing to do" /tmp/recipebox-seed2.log || fail "the second seed run is not a no-op"
echo "PASS: seed fills an empty /data and is idempotent"

echo "== add a recipe that is NOT in the demo data =="
curl -fsS -o /dev/null -X POST "$BASE/recipes" \
  --data-urlencode 'title=Nohut yemeği' \
  --data-urlencode $'ingredients=Nohut\nSoğan\nSalça' \
  --data-urlencode $'steps=Soğanı kavur.\nNohutu ekle ve pişir.' \
  -d language=tr
expect_on_page "$BASE" "Nohut yemeği" "recipe not visible after adding"

echo "== restart the same container =="
docker restart "$NAME" >/dev/null
wait_ready "$BASE"
docker exec "$NAME" test -f /data/recipebox.db || fail "/data/recipebox.db is not on the mounted volume"
expect_on_page "$BASE" "Nohut yemeği" "recipe lost on restart"
echo "PASS: survived a restart (REQ-003 criterion 4 — proves the app restarts with its mount intact;"
echo "      a restart alone does NOT prove the mount, see the negative control below)"

echo "== redeploy: new container, same /data =="
docker rm -f "$NAME" >/dev/null
run_container
expect_on_page "$BASE" "Nohut yemeği" "recipe lost on redeploy"
echo "PASS: survived a redeploy (REQ-003 criterion 5)"

echo "== negative control: same image, NO volume, new container (RVW-009) =="
docker run -d --name "$NEG" -p "127.0.0.1:${NEG_PORT}:${CONTAINER_PORT}" "$IMAGE" >/dev/null
for _ in $(seq 1 40); do curl -fsS -o /dev/null "$NEG_BASE/" 2>/dev/null && break; sleep 1; done
curl -fsS -o /dev/null -X POST "$NEG_BASE/recipes" \
  --data-urlencode 'title=Ephemeral' -d 'ingredients=x' -d 'steps=y' -d language=en
expect_on_page "$NEG_BASE" "Ephemeral" "recipe not visible in the negative control"
# a restart keeps the container's writable layer; only a NEW container depends on /data
docker rm -f "$NEG" >/dev/null
docker run -d --name "$NEG" -p "127.0.0.1:${NEG_PORT}:${CONTAINER_PORT}" "$IMAGE" >/dev/null
for _ in $(seq 1 40); do curl -fsS -o /dev/null "$NEG_BASE/" 2>/dev/null && break; sleep 1; done
if grep -qF "Ephemeral" <<<"$(curl -fsS "$NEG_BASE/")"; then
  fail "the recipe survived without a volume — the redeploy check proves nothing"
fi
echo "PASS: without /data a new container starts empty (the redeploy check depends on the mount)"

echo "== memory while serving =="
docker stats --no-stream --format 'memory: {{.MemUsage}} ({{.MemPerc}})' "$NAME"
mem_mib="$(docker stats --no-stream --format '{{.MemUsage}}' "$NAME" | awk '{print $1}' | sed 's/MiB$//')"
awk "BEGIN{exit !($mem_mib <= 512)}" || fail "RSS ${mem_mib} MiB exceeds the 512 MiB ceiling (REQ-101)"
echo "PASS: RSS ${mem_mib} MiB is within the 512 MiB ceiling (REQ-101 criterion 1)"

echo "== data on the volume =="
ls -l "$VOLUME"
