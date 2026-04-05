#!/bin/bash
# Usage: ./scripts/batch.sh <client-name> [count]
# Generates multiple posts for today from the planner.
# Default: generates all planned posts for today. Pass a count to limit.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
CLIENT="${1:?Usage: batch.sh <client-name> [count]}"
MAX_COUNT="${2:-0}"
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

echo "[batch] Client: $CLIENT | Date: $TODAY | Max: ${MAX_COUNT:-all}"

# Extract today's planned slugs from planner.json
SLUGS=$(python3 -c "
import json, sys
with open('$PLANNER') as f:
    data = json.load(f)
posts = data.get('schedule', {}).get('$TODAY', [])
planned = [p['suggestedSlug'] for p in posts if p.get('status') == 'planned']
max_count = int('$MAX_COUNT')
if max_count > 0:
    planned = planned[:max_count]
print('\n'.join(planned))
" 2>/dev/null)

if [ -z "$SLUGS" ]; then
  echo "[batch] No planned posts found for $TODAY"
  exit 0
fi

COUNT=0
TOTAL=$(echo "$SLUGS" | wc -l)
echo "[batch] Found $TOTAL posts to generate"

while IFS= read -r slug; do
  COUNT=$((COUNT + 1))
  echo ""
  echo "============================================"
  echo "[batch] Post $COUNT/$TOTAL: $slug"
  echo "============================================"

  "$SCRIPT_DIR/generate.sh" "$CLIENT" "$slug"

  echo "[batch] Completed: $slug"
done <<< "$SLUGS"

echo ""
echo "[batch] All done. Generated $COUNT posts for $CLIENT on $TODAY."
