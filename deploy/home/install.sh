#!/usr/bin/env bash
# Install RecipeBox as a systemd service on the home machine (REQ-006, DES-015/016).
#
#   sudo bash deploy/home/install.sh            # from a clone of this repository, on the machine
#
# Idempotent: running it twice changes nothing. It never seeds the database — the home instance holds her
# recipes, never the demo set (REQ-006 c4).
set -euo pipefail

SERVICE=recipebox
INSTALL_DIR=/opt/recipebox
DATA_DIR=/var/lib/recipebox
PORT=8000
UNIT_SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/recipebox.service"
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

say() { echo "== $*"; }
die() { echo "FAIL: $*" >&2; exit 1; }

[ "$(id -u)" -eq 0 ] || die "run this with sudo: sudo bash deploy/home/install.sh"
[ -f "$UNIT_SRC" ] || die "unit file not found at $UNIT_SRC"
[ -f "$REPO/pyproject.toml" ] || die "run this from a clone of the repository"
command -v uv >/dev/null 2>&1 || die "uv is not installed — see https://docs.astral.sh/uv/"

# 1. service user, data directory
if ! id "$SERVICE" >/dev/null 2>&1; then
  say "creating the unprivileged user $SERVICE"
  useradd --system --home-dir "$DATA_DIR" --shell /usr/sbin/nologin "$SERVICE"
else
  say "user $SERVICE already exists"
fi
install -d -o "$SERVICE" -g "$SERVICE" -m 0700 "$DATA_DIR"
say "data directory $DATA_DIR (0700, owned by $SERVICE)"

# 2. code and environment
install -d "$INSTALL_DIR"
say "copying the application to $INSTALL_DIR (no .git, no .env, no data)"
rsync -a --delete \
  --exclude '.git' --exclude '.env' --exclude 'data' --exclude '.venv' \
  --exclude '__pycache__' --exclude '.gse' --exclude 'docs' \
  "$REPO/" "$INSTALL_DIR/"
chown -R root:root "$INSTALL_DIR"
say "installing the runtime environment (no dev dependencies)"
( cd "$INSTALL_DIR" && uv sync --frozen --no-dev >/dev/null )
[ -x "$INSTALL_DIR/.venv/bin/uvicorn" ] || die "uvicorn is not in $INSTALL_DIR/.venv — the sync failed"

# 3. unit
say "installing $SERVICE.service"
install -m 0644 "$UNIT_SRC" "/etc/systemd/system/$SERVICE.service"
systemctl daemon-reload
systemctl enable "$SERVICE" >/dev/null
systemctl restart "$SERVICE"

# 4. what to expect
sleep 3
state="$(systemctl is-active "$SERVICE" || true)"
enabled="$(systemctl is-enabled "$SERVICE" || true)"
[ "$enabled" = "enabled" ] || die "$SERVICE is not enabled — it will not start at boot (REQ-006 c3)"
[ "$state" = "active" ] || die "$SERVICE is '$state', not active — journalctl -u $SERVICE -n 50"

address="$(hostname -I | awk '{print $1}')"
cat <<EOF

  RecipeBox is running and enabled at boot.

  Open on any phone or tablet in the house:  http://$address:$PORT

  Then verify, from ANOTHER device:
    tests/e2e/home_check.sh reach --url http://$address:$PORT
  and on this machine:
    tests/e2e/home_check.sh docker
    tests/e2e/home_check.sh data --db $DATA_DIR/recipebox.db
    tests/e2e/home_check.sh boot-pre   # then reboot, then boot-post --url ...
EOF
