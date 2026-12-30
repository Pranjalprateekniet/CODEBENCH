#!/usr/bin/env bash
set -euo pipefail
umask 077

FORCE=0
TARGET_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --force) FORCE=1; shift ;;
    --dir) TARGET_DIR="$2"; shift 2 ;;
    *) echo "Usage: $0 [--force] [--dir <path>]" >&2; exit 2 ;;
  esac
done

EXAMPLE="$TARGET_DIR/judge0.conf.example"
CONF="$TARGET_DIR/judge0.conf"

if [[ ! -f "$EXAMPLE" ]]; then
  echo "Missing template: $EXAMPLE" >&2
  exit 1
fi
if [[ -f "$CONF" && "$FORCE" -ne 1 ]]; then
  echo "Refusing to overwrite existing $CONF (pass --force to replace)." >&2
  exit 1
fi

AUTH_TOKEN="$(openssl rand -hex 32)"
PG_PASS="$(openssl rand -hex 32)"
REDIS_PASS="$(openssl rand -hex 32)"

sed \
  -e "s|replace-with-strong-random-token|$AUTH_TOKEN|" \
  -e "s|replace-with-strong-postgres-password|$PG_PASS|" \
  -e "s|replace-with-strong-redis-password|$REDIS_PASS|" \
  "$EXAMPLE" > "$CONF"

chmod 600 "$CONF"

if ! grep -q '^ENABLE_NETWORK=false$' "$CONF" || ! grep -q '^ALLOW_ENABLE_NETWORK=false$' "$CONF"; then
  echo "Security check failed: network isolation flags missing in $CONF" >&2
  exit 1
fi

echo "Generated $CONF (mode 600) with rotated secrets."
echo "Next: 1) docker compose up -d   2) set JUDGE0_AUTH_TOKEN in backend .env"

