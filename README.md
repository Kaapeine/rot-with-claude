# reels-while-thinking

A Claude Code plugin that auto-plays your reels when Claude starts working and pauses them when it's done.

## Requirements

- macOS
- Google Chrome
- An open tab with YouTube Shorts, Instagram Reels, or TikTok

## Setup

### 1. Make the hook scripts executable

```bash
chmod +x hooks/play.sh hooks/pause.sh
```

### 2. Allow Chrome Automation (one-time)

macOS will ask for permission the first time a script controls Chrome.
Go to **System Settings → Privacy & Security → Automation** and make sure
your terminal app (Terminal, iTerm2, etc.) is allowed to control Google Chrome.

### 3. Install the plugin

From inside a Claude Code session:

```
/plugin install /path/to/reels-while-thinking
```

Or from the CLI:

```bash
claude --plugin /path/to/reels-while-thinking
```

## How it works

| Hook | Event | Action |
|------|-------|--------|
| `PreToolUse` | Claude is about to use a tool | ▶ Plays video |
| `Stop` | Claude finishes responding | ⏸ Pauses video |
| `SubagentStop` | A subagent finishes | ⏸ Pauses video |

The AppleScript scans all open Chrome tabs and targets the first one matching:
- `youtube.com/shorts`
- `instagram.com/reels`
- `tiktok.com`

If no matching tab is found, the hook exits silently with no error.

## Adding more sites

Edit `hooks/control-reels.applescript` and add to the `reelPatterns` list:

```applescript
set reelPatterns to {"youtube.com/shorts", "instagram.com/reels", "tiktok.com", "yoursite.com"}
```

## Troubleshooting

**Nothing happens:**
Check Automation permissions in System Settings → Privacy & Security → Automation.

**Only plays once then stops:**
Some sites (Instagram) pause video when the tab loses focus. Keep the Chrome
window visible or use a Picture-in-Picture mode.

**Works on YouTube Shorts but not Instagram:**
Instagram uses a different video player. Try clicking the reel once manually
to "unlock" autoplay, then the hook will take over from there.
