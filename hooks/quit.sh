#!/usr/bin/env bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Stop watcher
WATCHER_PID_FILE="/tmp/reels-watcher.pid"
if [ -f "$WATCHER_PID_FILE" ]; then
  kill "$(cat "$WATCHER_PID_FILE")" 2>/dev/null || true
  rm -f "$WATCHER_PID_FILE"
fi

# Kill our Chrome instance
CHROME_PID_FILE="/tmp/reels-chrome.pid"
if [ -f "$CHROME_PID_FILE" ]; then
  kill "$(cat "$CHROME_PID_FILE")" 2>/dev/null || true
  rm -f "$CHROME_PID_FILE"
fi
