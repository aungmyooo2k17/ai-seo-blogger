#!/bin/bash
# Usage: ./scripts/publish.sh <client-name> [slug]
# Without slug: publishes all generated posts for today
# With slug: publishes that specific post

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
CLIENT="${1:?Usage: publish.sh <client-name> [slug]}"
SLUG="${2:-}"

echo "[publish] Client: $CLIENT"
echo "[publish] Date: $(date '+%Y-%m-%d %H:%M:%S')"

if [ -n "$SLUG" ]; then
  echo "[publish] Slug: $SLUG"
  python3 "$SCRIPT_DIR/publish.py" "$CLIENT" "$SLUG"
else
  echo "[publish] Publishing all generated posts for today"
  python3 "$SCRIPT_DIR/publish.py" "$CLIENT"
fi

echo "[publish] Done."
