#!/bin/bash
# Usage: ./scripts/plan.sh <client-name>
# Generates a weekly content plan by reading the keyword bank and filling the schedule.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
CLIENT="${1:?Usage: plan.sh <client-name>}"
CLIENT_DIR="$PROJECT_DIR/clients/$CLIENT"

# Validate client exists
if [ ! -d "$CLIENT_DIR" ]; then
  echo "Error: Client '$CLIENT' not found at $CLIENT_DIR"
  exit 1
fi

if [ ! -f "$CLIENT_DIR/planner.json" ]; then
  echo "Error: planner.json not found for client '$CLIENT'"
  exit 1
fi

echo "[plan] Starting weekly plan for client: $CLIENT"
echo "[plan] Date: $(date '+%Y-%m-%d %H:%M:%S')"

cd "$PROJECT_DIR"

claude --dangerously-skip-permissions -p \
  "You are running in PLAN mode for client: $CLIENT

Read CLAUDE.md for full instructions.

Steps:
1. Read all files in clients/$CLIENT/knowledge-base/
2. Read clients/$CLIENT/planner.json
3. Analyze the keyword bank and existing posts
4. Fill the weekly schedule for the next 7 days starting from today ($(date '+%Y-%m-%d'))
5. Write the updated planner.json back to clients/$CLIENT/planner.json

Follow CLAUDE.md PLAN mode instructions exactly."

echo "[plan] Done."
