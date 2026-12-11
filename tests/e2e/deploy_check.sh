#!/usr/bin/env bash
# TST-033 — REQ-103: the public course instance answers over HTTPS and keeps a recipe across a redeploy.
# TST-045 — REQ-103 c3 (same script): a write carrying a foreign Origin is refused with 403.
#
#   PUBLIC_URL=https://<host> EXPECTED_HOST=<host> ./tests/e2e/deploy_check.sh add
#       → asserts HTTPS 200 + the sample titles, creates a nonce-titled marker, prints MARKER_ID and MARKER
#   PUBLIC_URL=… EXPECTED_HOST=… MARKER_ID=<id> MARKER="<exact title>" ./tests/e2e/deploy_check.sh verify
#       → after the operator redeploys: asserts THAT marker survived. It does NOT delete it (RVW-085), so
#         the same command can be re-run and must give the same answer.
#   PUBLIC_URL=… EXPECTED_HOST=… MARKER_ID=<id> MARKER="<exact title>" ./tests/e2e/deploy_check.sh clean
#       → removes the marker once the evidence is recorded (identity-checked)
#
# Two phases because the redeploy between them is an operator action (DEC-007).
# It refuses any target that is not HTTPS, that resolves anywhere but a globally routable address, or whose
# host is not EXPECTED_HOST — the marker writes into a shared database, so a copy-pasted URL must fail loudly
# rather than land on a peer's instance (RVW-086).
set -euo pipefail

PHASE="${1:-add}"
PUBLIC_URL="${PUBLIC_URL:-}"
EXPECTED_HOST="${EXPECTED_HOST:-}"
MARKER_ID="${MARKER_ID:-}"
MARKER="${MARKER:-}"
EXPECTED_TITLES="${EXPECTED_TITLES:-Pancakes|Soupe à l|Mercimek çorbası}"
WORK="$(mktemp -d)"
MARKER_CREATED=0

fail() { echo "FAIL: $*" >&2; exit 1; }

url_host() { python3 -c 'import sys;from urllib.parse import urlparse;print(urlparse(sys.argv[1]).hostname or "")' "$1"; }

# Echo one of: ours | absent | reused | error:<code> | transport. Never collapses "not ours" into
# "gone": a 502 while the replacement container boots must not read as data loss (RVW-083).
marker_state() {
  local code
  if ! code="$(curl -q -sS --max-time 20 --connect-timeout 5 -o "$WORK/body" -w '%{http_code}' \
      "$PUBLIC_URL/recipes/$MARKER_ID" 2>/dev/null)"; then
    echo transport
    return 0
  fi
  case "$code" in
    200) if grep -qF -- "$MARKER" "$WORK/body"; then echo ours; else echo reused; fi ;;
    404) echo absent ;;
    *)   echo "error:$code" ;;
  esac
}

# A failed run must not leave debris on a public instance (RVW-068). The marker is removed only when its
# identity can be proven, and the flag is set as soon as the row exists — not after the id is parsed — so
# the failures that actually leave debris can still reach this trap (RVW-084).
cleanup_marker() {
  local rc=$?
  if [ "$MARKER_CREATED" = "1" ] && [ "$rc" != "0" ]; then
    if [ -n "$MARKER_ID" ] && [ -n "${MARKER:-}" ] && [ "$(marker_state)" = "ours" ]; then
      curl -q -sS --max-time 15 -o /dev/null -X POST "$PUBLIC_URL/recipes/$MARKER_ID/delete" || true
      echo "note: removed the marker created by this failed run" >&2
    else
      echo "note: a marker titled '$MARKER' may remain and its id is unknown — remove it by title" >&2
    fi
  fi
  rm -rf "$WORK"
  exit "$rc"
}
trap cleanup_marker EXIT

[ -n "$PUBLIC_URL" ] || fail "PUBLIC_URL is not set, e.g. PUBLIC_URL=https://recipebox.example.org"

# ---- refusals, before any request -------------------------------------------------------------
[ -n "$EXPECTED_HOST" ] || fail "EXPECTED_HOST is not set — name the host you expect to write to (RVW-086)"
[ "$(url_host "$PUBLIC_URL")" = "$EXPECTED_HOST" ] ||
  fail "PUBLIC_URL host is '$(url_host "$PUBLIC_URL")', EXPECTED_HOST is '$EXPECTED_HOST' — refusing (RVW-086)"

# Whitelist, not blacklist (RVW-067): accept only globally routable addresses. A blacklist of
# loopback/private/link-local let 100.64.0.0/10 (every Tailscale node) and NAT64 prefixes through.
python3 - "$PUBLIC_URL" <<'PY'
import ipaddress, socket, sys
from urllib.parse import urlparse

url = urlparse(sys.argv[1])
if url.scheme != "https":
    sys.exit(f"FAIL: {url.scheme or 'no scheme'} is not https — this check only speaks HTTPS")
host = url.hostname or ""
try:
    addresses = {info[4][0] for info in socket.getaddrinfo(host, None)}
except OSError as exc:
    sys.exit(f"FAIL: cannot resolve {host}: {exc}")
if not addresses:
    sys.exit(f"FAIL: {host} resolved to nothing")
for raw in addresses:
    ip = ipaddress.ip_address(raw)
    if not ip.is_global or ip.is_reserved or ip.is_multicast:
        sys.exit(f"FAIL: {host} resolves to {ip} — not a globally routable address, refusing (DEC-007)")
PY

# ---- helpers ----------------------------------------------------------------------------------
fetch() {  # $1 = path; body in $WORK/body, status code on stdout
  curl -q -sS --max-time 20 --connect-timeout 5 -o "$WORK/body" -w '%{http_code}' "$PUBLIC_URL$1"
}

fetch_or_fail() {  # same, but a transport error becomes a reported failure (RVW-066)
  local code
  code="$(fetch "$1")" || fail "GET $1 failed at the transport layer (curl exit $?)"
  printf '%s' "$code"
}

expect_on_page() {  # $1 = path, $2 = text
  local code
  code="$(fetch_or_fail "$1")"
  [ "$code" = "200" ] || fail "GET $1 answered $code, expected 200"
  grep -qF -- "$2" "$WORK/body" || fail "$2 is not listed on $1"
}

require_marker() {  # phase 2/3 need the id AND the exact title
  [ -n "$MARKER_ID" ] || fail "MARKER_ID is not set — pass the id printed by 'add'"
  case "$MARKER_ID" in
    ''|*[!0-9]*) fail "MARKER_ID must be a number, got '$MARKER_ID' (RVW-064)" ;;
  esac
  [ -n "$MARKER" ] || fail "MARKER is not set — pass the exact title printed by 'add'"
}

delete_marker() {
  local code
  code="$(curl -q -sS --max-time 20 -o /dev/null -w '%{http_code}' -X POST "$PUBLIC_URL/recipes/$MARKER_ID/delete")" \
    || fail "DELETE of marker $MARKER_ID failed at the transport layer"
  case "$code" in
    200|303) ;;
    *) fail "DELETE of marker $MARKER_ID answered $code, expected 200/303 (RVW-068)" ;;
  esac
  [ "$(fetch_or_fail "/recipes/$MARKER_ID")" = "404" ] ||
    fail "the marker still answers after deletion — remove it by hand"
  echo "PASS: marker removed"
}

case "$PHASE" in
  add)
    echo "== phase 1: $PUBLIC_URL =="
    echo "PHASE_AT=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    [ "$(fetch_or_fail "/")" = "200" ] || fail "GET / did not answer 200 over HTTPS"

    IFS='|' read -ra titles <<<"$EXPECTED_TITLES"
    for title in "${titles[@]}"; do expect_on_page "/" "$title"; done
    echo "PASS: the public instance answers 200 over HTTPS and lists the sample recipes"

    # TST-045 — REQ-103 c3: a write from another origin must be refused (advisor #5).
    # It targets a non-existent id so that an unprotected build leaves nothing behind: 404 = the request
    # reached the route (unprotected), 403 = refused.
    origin_code="$(curl -q -sS --max-time 20 -o /dev/null -w '%{http_code}' -X POST \
      "$PUBLIC_URL/recipes/999999/delete" -H 'Origin: https://evil.example')" \
      || fail "the foreign-Origin probe failed at the transport layer"
    [ "$origin_code" = "403" ] ||
      fail "a POST with a foreign Origin answered $origin_code, expected 403 — this build has no cross-site guard (advisor #5)"
    echo "PASS: a write carrying a foreign Origin is refused (REQ-103 c3)"

    # An unguessable nonce makes the title unique to this run, so "clean by id" cannot hit a peer's row
    # even if the id is guessed (RVW-086).
    NONCE="$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n')"
    MARKER="GSE probe $(date -u +%Y-%m-%dT%H:%M:%SZ) $NONCE"
    status="$(curl -q -sS --max-time 20 -o /dev/null -D "$WORK/headers" -w '%{http_code}' -X POST "$PUBLIC_URL/recipes" \
      --data-urlencode "title=$MARKER" \
      --data-urlencode $'ingredients=probe\nprobe' \
      --data-urlencode 'steps=probe' \
      -d language=en)" || fail "POST /recipes failed at the transport layer (title '$MARKER')"

    case "$status" in
      301|302|303|307) MARKER_CREATED=1 ;;   # the row exists from here on, whatever happens next
      *) fail "POST /recipes answered $status, expected a redirect — no marker was created" ;;
    esac

    location="$(awk 'tolower($1)=="location:"{print $2}' "$WORK/headers" | tr -d '\r' | tail -1)"
    [ -n "$location" ] ||
      fail "the marker WAS created (status $status) but no Location header came back — its title is '$MARKER'; remove it by title"
    MARKER_ID="$(basename "${location%%\?*}")"
    case "$MARKER_ID" in
      ''|*[!0-9]*) fail "could not read a numeric id from Location: $location — the marker is titled '$MARKER'" ;;
    esac

    echo "MARKER_ID=$MARKER_ID"
    echo "MARKER=$MARKER"
    echo "PASS: marker created — redeploy, then run verify (which no longer deletes it):"
    echo "  PUBLIC_URL=$PUBLIC_URL EXPECTED_HOST=$EXPECTED_HOST MARKER_ID=$MARKER_ID MARKER=\"$MARKER\" $0 verify"
    ;;

  verify)
    require_marker
    echo "== phase 2: marker $MARKER_ID must be exactly '$MARKER' after the redeploy =="
    echo "PHASE_AT=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    state="$(marker_state)"
    case "$state" in
      ours)
        echo "PASS: the marker survived the redeploy (REQ-103)"
        echo "MARKER_ID=$MARKER_ID"
        echo "MARKER=$MARKER"
        echo "NOTE: verify leaves the marker in place so this command can be re-run (RVW-085)."
        echo "      When the evidence is recorded, remove it:"
        echo "  PUBLIC_URL=$PUBLIC_URL EXPECTED_HOST=$EXPECTED_HOST MARKER_ID=$MARKER_ID MARKER=\"$MARKER\" $0 clean"
        ;;
      absent)
        fail "the marker is gone after the redeploy — the instance lost data (REQ-103 c3)" ;;
      reused)
        fail "id $MARKER_ID now labels a different recipe — the database was reset and ids were reused" ;;
      transport)
        fail "transport error reading /recipes/$MARKER_ID — survival undecided, re-run verify" ;;
      error:*)
        fail "the instance answered ${state#error:} on /recipes/$MARKER_ID — survival undecided, re-run verify" ;;
      *)
        fail "unexpected state '$state'" ;;
    esac
    ;;

  clean)
    require_marker
    echo "== clean: removing marker $MARKER_ID =="
    state="$(marker_state)"
    case "$state" in
      ours) delete_marker ;;
      absent) echo "NOTE: /recipes/$MARKER_ID is already gone — nothing to remove" >&2 ;;
      reused) fail "/recipes/$MARKER_ID is a different recipe — refusing to delete it (RVW-064)" ;;
      transport) fail "transport error reading /recipes/$MARKER_ID — try again" ;;
      error:*) fail "the instance answered ${state#error:} — try again later" ;;
    esac
    ;;

  *)
    fail "unknown phase '$PHASE' — use 'add', 'verify' or 'clean'"
    ;;
esac
