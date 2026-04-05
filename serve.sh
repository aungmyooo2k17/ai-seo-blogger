#!/bin/bash
# Blog Planner Server
# Serves static files + API endpoints to run scripts
# Open http://localhost:3000/templates/planner-viewer.html

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
echo "Starting Blog Planner server..."
echo "Open: http://localhost:3000/templates/planner-viewer.html"
python3 "$SCRIPT_DIR/server.py"
