#!/usr/bin/env osascript

# Usage: control-reels.applescript [play|pause]
# Finds the first Chrome tab with a video on YouTube Shorts or Instagram Reels
# and plays or pauses it.

on run argv
  set action to item 1 of argv

  if action is "play" then
    set jsCommand to "(function(){var v=Array.from(document.querySelectorAll('video')).find(function(v){return v.readyState>0||v.currentSrc});if(v)v.play();function adv(){window._reelsShouldAdvance=true}function att(vid){if(!vid)return;vid.removeAttribute('loop');if(vid._rl)return;vid._rl=true;new MutationObserver(function(ms){ms.forEach(function(m){if(m.attributeName==='loop'&&vid.hasAttribute('loop'))vid.removeAttribute('loop')})}).observe(vid,{attributes:true,attributeFilter:['loop']});vid.addEventListener('ended',adv)}att(v);if(!window._reelsAA){window._reelsAA=true;new MutationObserver(function(){att(Array.from(document.querySelectorAll('video')).find(function(v){return v.readyState>0||v.currentSrc}))}).observe(document.body,{childList:true,subtree:true})}})()"
  else
    set jsCommand to "Array.from(document.querySelectorAll('video')).find(v => v.readyState > 0 || v.currentSrc)?.pause()"
  end if

  set reelPatterns to {"youtube.com/shorts", "instagram.com/reels", "tiktok.com"}

  tell application "Google Chrome"
    set foundTab to false
    set foundWindow to false

    repeat with w in windows
      repeat with t in tabs of w
        set tabURL to URL of t
        repeat with pattern in reelPatterns
          if tabURL contains pattern then
            execute t javascript jsCommand
            set foundTab to true
            set foundWindow to w
            exit repeat
          end if
        end repeat
        if foundTab then exit repeat
      end repeat
      if foundTab then exit repeat
    end repeat

    if not foundTab then
      -- No reels tab found, do nothing silently
      return
    end if

    if action is "play" then
      set index of foundWindow to 1
      activate
    end if
  end tell

  if action is "pause" then
    tell application "iTerm2" to activate
  end if
end run
