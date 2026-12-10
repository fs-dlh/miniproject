#!/usr/bin/env bash
# TST-033 — REQ-103: the public course instance answers over HTTPS and keeps a recipe across a redeploy.
#
#   PUBLIC_URL=https://<host> ./tests/e2e/deploy_check.sh add
#       → asserts HTTPS 200 + the sample titles, creates a marker, prints MARKER_ID and MARKER
#   PUBLIC_URL=https://<host> MARKER_ID=<id> MARKER="<exact title>" ./tests/e2e/deploy_check.sh verify
#       → after the operator redeploys: asserts THAT marker survived, then deletes it
#   PUBLIC_URL=https://<host> MARKER_ID=<id> MARKER="<exact title>" ./tests/e2e/deploy_check.sh clean
#       → removes a marker left behind by an abandoned run (identity-checked, no assert on survival)
#
# Two phases because the redeploy between them is an operator action (DEC-007).
# It refuses any target that is not HTTPS or that resolves anywhere but a globally routable address.
set -euo pipefail

PHASE="${1:-add}"
PUBLIC_URL="${PUBLIC_URL:-}"
MARKER_ID="${MARKER_ID:-}"
MARKER="${MARKER:-}"
EXPECTED_TITLES="${EXPECTED_TITLES:-Pancakes|Soupe à l|Mercimek çorbası}"
WORK="$(mktemp -d)"
MARKER_CREATED=0

fail() { echo "FAIL: $*" >&2; exit 1; }

cleanup_work() { rm -rf "$WORK"; }
# A failed run must not leave debris on a public instance (RVW-068). Only the marker is removed, and only
# when this process created it and its identity can be proven.
cleanup_marker() {
  local rc=$?
  cleanup_work
  if [ "$MARKER_CREATED" = "1" ] && [ "$rc" != "0" ] && [ -n "${MARKER:-}" ] && [ -n "$MARKER_ID" ]; then
    curl -q -sS --max-time 15 -o /dev/null -X POST "$PUBLIC_URL/recipes/$MARKER_ID/delete" || true
    echo "note: removed the marker created by this failed run" >&2
  fi
  exit "$rc"
}
trap cleanup_marker EXIT

[ -n "$PUBLIC_URL" ] || fail "PUBLIC_URL is not set, e.g. PUBLIC_URL=https://recipebox.example.org"

# ---- refusals, before any request -------------------------------------------------------------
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

# Returns 0 when the row at /recipes/$MARKER_ID is *this* marker, 1 otherwise.
is_our_marker() {
  local code
  code="$(fetch_or_fail "/recipes/$MARKER_ID")"
  [ "$code" = "200" ] || return 1
  grep -qF -- "$MARKER" "$WORK/body" || return 1
  return 0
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

    MARKER="GSE probe $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    location="$(curl -q -sS --max-time 20 -o /dev/null -D - -X POST "$PUBLIC_URL/recipes" \
      --data-urlencode "title=$MARKER" \
      --data-urlencode $'ingredients=probe\nprobe' \
      --data-urlencode 'steps=probe' \
      -d language=en | tr -d '\r' | awk 'tolower($1)=="location:"{print $2}')"
    [ -n "$location" ] || fail "creating the marker returned no Location header (status was not a redirect)"

    MARKER_ID="$(basename "${location%%\?*}")"
    case "$MARKER_ID" in
      ''|*[!0-9]*) fail "could not read a numeric id from Location: $location" ;;
    esac
    MARKER_CREATED=1

    echo "MARKER_ID=$MARKER_ID"
    echo "MARKER=$MARKER"
    echo "PASS: marker created — redeploy, then run:"
    echo "  PUBLIC_URL=$PUBLIC_URL MARKER_ID=$MARKER_ID MARKER=\"$MARKER\" $0 verify"
    ;;

  verify)
    require_marker
    echo "== phase 2: marker $MARKER_ID must be exactly '$MARKER' after the redeploy =="
    echo "PHASE_AT=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    if is_our_marker; then
      echo "PASS: the marker survived the redeploy (REQ-103)"
      MARKER_CREATED=0        # ownership proven; delete below, not in the trap
      delete_marker
    else
      # The row is gone, or it is somebody else's after a database reset. Never delete an unproven id
      # (RVW-064): ids restart at 1 when /data is lost, which is exactly the failure being tested.
      echo "NOTE: no row at /recipes/$MARKER_ID carries this marker — not deleting anything." >&2
      fail "the marker is gone after the redeploy — the instance lost data (REQ-103 c3)"
    fi
    ;;

  clean)
    require_marker
    echo "== clean: removing an abandoned marker =="
    if is_our_marker; then delete_marker; else
      echo "NOTE: /recipes/$MARKER_ID is not this marker — nothing removed" >&2
    fi
    ;;

  *)
    fail "unknown phase '$PHASE' — use 'add', 'verify' or 'clean'"
    ;;
esac
