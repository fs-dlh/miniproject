#!/usr/bin/env bash
# TST-046 — REQ-006 c1: reachable from another device on the LAN
# TST-047 — REQ-006 c2: no Docker in the running path
# TST-048 — REQ-006 c3: survives a reboot unattended
# TST-049 — REQ-006 c4: her recipes, never the samples
# TST-050 — REQ-006 c5 and REQ-101 c1: RSS on the machine, under 512 MB
#
#   home_check.sh reach   --url http://<machine>:8000   # c1 — from ANOTHER device on the LAN
#   home_check.sh docker                                # c2 — no Docker in the running path
#   home_check.sh data    --db /var/lib/recipebox/recipebox.db   # c4 — her recipes, not the samples
#   home_check.sh rss     --pid <uvicorn pid>           # c5 — under 512 MB on this machine
#   home_check.sh boot-pre                              # c3 — before the reboot (unit enabled)
#   home_check.sh boot-post --url http://<machine>:8000 # c3 — after it, unattended
#
# Operator-run by design (the level is `e2e home`): every assertion is about the machine, the network it sits
# on, or a reboot. A check that runs on the machine against 127.0.0.1 does not satisfy c1 and is refused.
set -euo pipefail

FAILS=0
pass() { echo "PASS: $*"; }
fail() { echo "FAIL: $*" >&2; FAILS=$((FAILS + 1)); }
die() { echo "FAIL: $*" >&2; exit 1; }

arg() {  # arg NAME DEFAULT
  local want="--$1" prev=""
  shift
  local default="${1:-}"
  for a in "$@"; do [ "$prev" = "$want" ] && { echo "$a"; return; }; prev="$a"; done
  echo "$default"
}

[ $# -ge 1 ] || die "usage: home_check.sh <reach|docker|data|rss|boot-pre|boot-post> [--flag value]"
PHASE="$1"; shift

case "$PHASE" in
  reach)
    URL="$(arg url "" "$@")"
    [ -n "$URL" ] || die "--url is required, e.g. --url http://192.168.1.20:8000"
    case "$URL" in
      *127.0.0.1*|*localhost*)
        die "refusing $URL — a check from the machine itself does not prove LAN reachability (REQ-006 c1)" ;;
    esac
    code="$(curl -q -sS --max-time 10 -o /tmp/home_check_body -w '%{http_code}' "$URL/" || true)"
    [ "$code" = "200" ] || fail "GET $URL/ answered $code, expected 200"
    [ "$code" = "200" ] && pass "reachable from this device over the LAN ($code)"
    if [ "$code" = "200" ]; then
      grep -q 'RecipeBox' /tmp/home_check_body || fail "the page does not look like RecipeBox"
      grep -q 'No recipes yet' /tmp/home_check_body && fail "the box is empty — check the DATA_DIR"
      grep -q 'RecipeBox' /tmp/home_check_body && pass "the served page is RecipeBox"
    fi
    ;;

  docker)
    if command -v docker >/dev/null 2>&1; then
      running="$(docker ps --format '{{.Names}}' 2>/dev/null | grep -i recipebox || true)"
      [ -z "$running" ] || fail "a RecipeBox container is running: $running (REQ-006 c2 forbids it)"
      [ -z "$running" ] && pass "no RecipeBox container is running"
    else
      pass "docker is not installed on this machine — nothing can be containerised"
    fi
    pid="$(pgrep -f 'uvicorn app.main:app' | head -1 || true)"
    [ -n "$pid" ] || fail "no 'uvicorn app.main:app' process found"
    [ -n "$pid" ] && pass "the serving process is uvicorn (pid $pid)"
    ;;

  data)
    DB="$(arg db "" "$@")"
    [ -n "$DB" ] || die "--db is required, e.g. --db /var/lib/recipebox/recipebox.db"
    [ -f "$DB" ] || die "no database at $DB (REQ-006 c4)"
    command -v sqlite3 >/dev/null 2>&1 || die "sqlite3 is not installed — cannot inspect $DB"
    total="$(sqlite3 "$DB" 'SELECT COUNT(*) FROM recipes')"
    demos="$(sqlite3 "$DB" "SELECT COUNT(*) FROM recipes WHERE title IN ('Pancakes','Soupe à l''oignon','Mercimek çorbası')")"
    [ "$total" -gt 0 ] || fail "the database is empty"
    [ "$total" -gt 0 ] && pass "the database holds $total recipe(s)"
    [ "$demos" -eq 0 ] || fail "$demos demo title(s) present — this is the sample set, not her data (c4)"
    [ "$demos" -eq 0 ] && pass "no demo titles present"
    perms="$(stat -c '%a' "$DB")"
    case "$perms" in 600|640) pass "database permissions are $perms" ;; *) fail "database permissions are $perms, expected 600" ;; esac
    ;;

  rss)
    PID="$(arg pid "" "$@")"
    [ -n "$PID" ] || PID="$(pgrep -f 'uvicorn app.main:app' | head -1 || true)"
    [ -n "$PID" ] || die "no uvicorn process — pass --pid"
    rss_kb="$(awk '/VmRSS/{print $2}' "/proc/$PID/status")"
    mb=$(( rss_kb / 1024 ))
    [ "$mb" -lt 512 ] || fail "RSS is ${mb} MB, the bound is 512 MB (c5)"
    [ "$mb" -lt 512 ] && pass "RSS is ${mb} MB on this machine (c5)"
    ;;

  boot-pre)
    systemctl is-enabled recipebox >/dev/null 2>&1 || die "recipebox.service is not enabled — it will not start at boot (c3)"
    pass "recipebox.service is enabled"
    echo "now reboot the machine, wait, and run: home_check.sh boot-post --url <same url>"
    ;;

  boot-post)
    URL="$(arg url "" "$@")"
    [ -n "$URL" ] || die "--url is required"
    deadline=$((SECONDS + 60))
    until [ "$(curl -q -sS --max-time 5 -o /dev/null -w '%{http_code}' "$URL/" || true)" = "200" ]; do
      [ "$SECONDS" -lt "$deadline" ] || die "the URL did not answer 200 within 60 s of the reboot (c3)"
      sleep 3
    done
    pass "answered 200 within $SECONDS s of the reboot, without anyone logging in (c3)"
    ;;

  *) die "unknown phase '$PHASE'" ;;
esac

[ "$FAILS" -eq 0 ] || { echo "FAILED: $FAILS assertion(s)" >&2; exit 1; }
