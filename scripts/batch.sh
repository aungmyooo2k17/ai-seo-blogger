#!/bin/bash
# Usage: ./scripts/batch.sh <client-name>
# Generates all planned posts for today from the planner.

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
CLIENT="${1:?Usage: batch.sh <client-name>}"
CLIENT_DIR="$PROJECT_DIR/clients/$CLIENT"
TODAY=$(date '+%Y-%m-%d')

# Validate client exists
if [ ! -d "$CLIENT_DIR" ]; then
  echo "Error: Client '$CLIENT' not found at $CLIENT_DIR"
  exit 1
fi

PLANNER="$CLIENT_DIR/planner.json"
if [ ! -f "$PLANNER" ]; then
  echo "Error: planner.json not found for client '$CLIENT'"
  exit 1
fi

echo "[batch] Client: $CLIENT | Date: $TODAY"

# Extract ALL planned slugs for today (handles both array and object format)
SLUGS=$(python3 -c "
import json, sys
try:
    with open('$PLANNER') as f:
        data = json.load(f)
    entry = data.get('schedule', {}).get('$TODAY', [])
    posts = entry if isinstance(entry, list) else [entry]
    planned = [p['suggestedSlug'] for p in posts if p.get('status') == 'planned' and p.get('suggestedSlug')]
    print('\n'.join(planned))
except Exception as e:
    print(f'Error reading planner: {e}', file=sys.stderr)
    sys.exit(1)
")

if [ -z "$SLUGS" ]; then
  echo "[batch] No planned posts found for $TODAY"
  exit 0
fi

TOTAL=$(echo "$SLUGS" | wc -l)
echo "[batch] Found $TOTAL posts to generate for today"
echo "[batch] Slugs: $SLUGS"

COUNT=0
FAILED=0

for slug in $SLUGS; do
  COUNT=$((COUNT + 1))
  echo ""
  echo "============================================"
  echo "[batch] Post $COUNT/$TOTAL: $slug"
  echo "============================================"

  if "$SCRIPT_DIR/generate.sh" "$CLIENT" "$slug" </dev/null; then
    echo "[batch] Completed: $slug"
  else
    echo "[batch] FAILED: $slug (exit code: $?) — continuing with next post"
    FAILED=$((FAILED + 1))
  fi

done

echo ""
echo "============================================"
echo "[batch] Finished. Generated $((COUNT - FAILED))/$TOTAL posts for $CLIENT on $TODAY."
if [ "$FAILED" -gt 0 ]; then
  echo "[batch] $FAILED post(s) failed."
fi
