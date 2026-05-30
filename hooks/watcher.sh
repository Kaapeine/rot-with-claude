#!/usr/bin/env bash
# Background watcher — polls for _reelsShouldAdvance flag set by JS ended handler,
# then sends a real OS-level Down Arrow keystroke that YouTube Shorts trusts.

PID_FILE="/tmp/reels-watcher.pid"
echo $$ > "$PID_FILE"
trap 'rm -f "$PID_FILE"; exit' INT TERM EXIT

while true; do
  sleep 1

  SHOULD_ADVANCE=$(osascript 2>/dev/null << 'APPLESCRIPT'
tell application "Google Chrome"
  try
    return execute tab 1 of window 1 javascript "window._reelsShouldAdvance ? 'true' : 'false'"
  on error
    return "false"
  end try
end tell
APPLESCRIPT
  )

  if [ "$SHOULD_ADVANCE" = "true" ]; then
    osascript 2>/dev/null << 'APPLESCRIPT'
tell application "Google Chrome"
  try
    execute tab 1 of window 1 javascript "window._reelsShouldAdvance = false"
    activate
  end try
end tell
delay 0.15
tell application "System Events"
  key code 125
end tell
APPLESCRIPT
  fi
done
