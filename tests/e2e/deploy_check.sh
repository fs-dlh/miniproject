#!/usr/bin/env bash
# TST-033 — REQ-103: the public course instance answers over HTTPS and keeps a recipe across a redeploy.
#
#   PUBLIC_URL=https://<host> ./tests/e2e/deploy_check.sh add       # asserts, then creates the marker
#   PUBLIC_URL=https://<host> MARKER_ID=<id> ./tests/e2e/deploy_check.sh verify
#
# Two phases because the redeploy between them is an operator action (DEC-007). The script refuses any
# target that is not HTTPS or that resolves to a loopback / private / link-local address: this check must
# never be pointed at the home instance by a mistyped variable.
set -euo pipefail

PHASE="${1:-add}"
PUBLIC_URL="${PUBLIC_URL:-}"
MARKER_ID="${MARKER_ID:-}"
EXPECTED_TITLES="${EXPECTED_TITLES:-Pancakes|Soupe à l|Mercimek çorbası}"
WORK="$(mktemp -d)"

fail() { echo "FAIL: $*" >&2; exit 1; }
cleanup() { rm -rf "$WORK"; }
trap cleanup EXIT

[ -n "$PUBLIC_URL" ] || fail "PUBLIC_URL is not set, e.g. PUBLIC_URL=https://recipebox.example.org"

# ---- refusals, before any request -------------------------------------------------------------
python3 - "$PUBLIC_URL" <<'PY'
import ipaddress, socket, sys
from urllib.parse import urlparse

url = urlparse(sys.argv[1])
if url.scheme != "https":
    sys.exit(f"FAIL: {url.scheme or 'no scheme'} is not https — this check only speaks HTTPS")
host = url.hostname or ""
try:
    infos = socket.getaddrinfo(host, None)
except OSError as exc:
    sys.exit(f"FAIL: cannot resolve {host}: {exc}")
for info in infos:
    ip = ipaddress.ip_address(info[4][0])
    if ip.is_loopback or ip.is_private or ip.is_link_local:
        sys.exit(f"FAIL: {host} resolves to {ip} — refusing to probe a private/loopback host (DEC-007)")
PY

# ---- helpers ----------------------------------------------------------------------------------
fetch() {  # $1 = path, writes body to $WORK/body, echoes the status code
  curl -sS -o "$WORK/body" -w '%{http_code}' "$PUBLIC_URL$1"
}

expect_on_page() {  # $1 = path, $2 = title
  local code
  code="$(fetch "$1")"
  [ "$code" = "200" ] || fail "GET $1 answered $code, expected 200"
  grep -qF -- "$2" "$WORK/body" || fail "$2 is not listed on $1"
}

case "$PHASE" in
  add)
    echo "== phase 1: $PUBLIC_URL =="
    code="$(fetch "/")"
    [ "$code" = "200" ] || fail "GET / answered $code, expected 200 over HTTPS"

    IFS='|' read -ra titles <<<"$EXPECTED_TITLES"
    for title in "${titles[@]}"; do expect_on_page "/" "$title"; done
    echo "PASS: the public instance answers 200 over HTTPS and lists the sample recipes"

    marker="GSE probe $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    location="$(curl -sS -o /dev/null -D - -X POST "$PUBLIC_URL/recipes" \
      --data-urlencode "title=$marker" \
      --data-urlencode $'ingredients=probe\nprobe' \
      --data-urlencode $'steps=probe' \
      -d language=en | tr -d '\r' | awk 'tolower($1)=="location:"{print $2}')"
    [ -n "$location" ] || fail "creating the marker returned no Location header (status was not a redirect)"
    id="${location##*/}"
    echo "MARKER_ID=$id"
    echo "PASS: marker '$marker' created — redeploy, then run: MARKER_ID=$id $0 verify"
    ;;

  verify)
    [ -n "$MARKER_ID" ] || fail "MARKER_ID is not set — pass the id printed by the add phase"
    echo "== phase 2: marker $MARKER_ID must have survived the redeploy =="
    code="$(fetch "/recipes/$MARKER_ID")"
    survived=0
    if [ "$code" = "200" ] && grep -qF "GSE probe" "$WORK/body"; then
      survived=1
      echo "PASS: the marker survived the redeploy (REQ-103)"
    fi

    # delete the marker whether or not it survived, so a failed check leaves no debris
    curl -sS -o /dev/null -X POST "$PUBLIC_URL/recipes/$MARKER_ID/delete" || true
    gone="$(fetch "/recipes/$MARKER_ID")"
    [ "$gone" = "404" ] || echo "WARN: the marker still answers $gone after deletion — remove it by hand"

    [ "$survived" = "1" ] || fail "the marker is gone after the redeploy — the instance lost data (REQ-103 c3)"
    ;;

  *)
    fail "unknown phase '$PHASE' — use 'add' or 'verify'"
    ;;
esac
