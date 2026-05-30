#!/usr/bin/env bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

osascript "$SCRIPT_DIR/control-reels.applescript" play 2>/dev/null || true

# Start watcher if not already running, fully detached from this process group
PID_FILE="/tmp/reels-watcher.pid"
if [ ! -f "$PID_FILE" ] || ! kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
  nohup bash "$SCRIPT_DIR/watcher.sh" > /tmp/reels-watcher.log 2>&1 &
  disown
fi
