#!/usr/bin/env osascript

on ensureJSEnabled(targetTab)
  try
    tell application "Google Chrome"
      execute targetTab javascript "1"
    end tell
  on error errMsg
    if errMsg contains "turned off" then
      tell application "Google Chrome" to activate
      delay 0.2
      tell application "System Events"
        tell process "Google Chrome"
          try
            click menu item "Allow JavaScript from Apple Events" of menu 1 of menu item "Developer" of menu 1 of menu bar item "View" of menu bar 1
          end try
        end tell
      end tell
      delay 0.3
    end if
  end try
end ensureJSEnabled

on run argv
  set action to item 1 of argv
  set defaultURL to "https://www.youtube.com/shorts"

  if action is "play" then
    set jsCommand to "(function(){var v=Array.from(document.querySelectorAll('video')).find(function(v){return v.readyState>0||v.currentSrc});if(v)v.play();function adv(){window._reelsShouldAdvance=true}function att(vid){if(!vid)return;vid.removeAttribute('loop');if(vid._rl)return;vid._rl=true;new MutationObserver(function(ms){ms.forEach(function(m){if(m.attributeName==='loop'&&vid.hasAttribute('loop'))vid.removeAttribute('loop')})}).observe(vid,{attributes:true,attributeFilter:['loop']});vid.addEventListener('ended',adv)}att(v);if(!window._reelsAA){window._reelsAA=true;new MutationObserver(function(){att(Array.from(document.querySelectorAll('video')).find(function(v){return v.readyState>0||v.currentSrc}))}).observe(document.body,{childList:true,subtree:true})}})()"
  else
    set jsCommand to "Array.from(document.querySelectorAll('video')).find(v => v.readyState > 0 || v.currentSrc)?.pause()"
  end if

  set reelPatterns to {"youtube.com/shorts", "instagram.com/reels", "tiktok.com"}

  set foundTab to missing value
  set foundWindow to missing value

  tell application "Google Chrome"
    activate
    delay 0.5

    repeat with w in windows
      repeat with t in tabs of w
        set tabURL to URL of t
        repeat with pattern in reelPatterns
          if tabURL contains pattern then
            set foundTab to t
            set foundWindow to w
            exit repeat
          end if
        end repeat
        if foundTab is not missing value then exit repeat
      end repeat
      if foundTab is not missing value then exit repeat
    end repeat

    if foundTab is missing value then
      if (count of windows) is 0 then
        make new window
        delay 1
      end if
      set foundTab to (make new tab at end of tabs of window 1 with properties {URL:defaultURL})
      set foundWindow to window 1
      set index of foundWindow to 1
      delay 3
    end if
  end tell

  my ensureJSEnabled(foundTab)

  tell application "Google Chrome"
    execute foundTab javascript jsCommand
    if action is "play" then
      set index of foundWindow to 1
      activate
    end if
  end tell

  if action is "pause" then
    tell application "iTerm2" to activate
  end if
end run
