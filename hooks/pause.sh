#!/usr/bin/env bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

osascript "$SCRIPT_DIR/control-reels.applescript" pause 2>/dev/null || true

# Stop watcher
PID_FILE="/tmp/reels-watcher.pid"
if [ -f "$PID_FILE" ]; then
  kill "$(cat "$PID_FILE")" 2>/dev/null || true
  rm -f "$PID_FILE"
fi
