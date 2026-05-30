#!/usr/bin/env python3
"""Play or pause video in a reels tab via Chrome DevTools Protocol."""

import json, sys, subprocess, time, socket, os, urllib.request
import websocket

ACTION = sys.argv[1] if len(sys.argv) > 1 else "play"
DEFAULT_URL = "https://www.youtube.com/shorts"
PATTERNS = ["youtube.com/shorts", "instagram.com/reels", "tiktok.com"]
CDP_PORT = 9222
CHROME_APP = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
USER_DATA_DIR = "/tmp/reels-chrome-profile"
PID_FILE = "/tmp/reels-chrome.pid"

PLAY_JS = "(function(){var v=Array.from(document.querySelectorAll('video')).find(function(v){return v.readyState>0||v.currentSrc});if(v)v.play();function adv(){window._reelsShouldAdvance=true}function att(vid){if(!vid)return;vid.removeAttribute('loop');if(vid._rl)return;vid._rl=true;new MutationObserver(function(ms){ms.forEach(function(m){if(m.attributeName==='loop'&&vid.hasAttribute('loop'))vid.removeAttribute('loop')})}).observe(vid,{attributes:true,attributeFilter:['loop']});vid.addEventListener('ended',adv)}att(v);if(!window._reelsAA){window._reelsAA=true;new MutationObserver(function(){att(Array.from(document.querySelectorAll('video')).find(function(v){return v.readyState>0||v.currentSrc}))}).observe(document.body,{childList:true,subtree:true})}})()"
PAUSE_JS = "Array.from(document.querySelectorAll('video')).find(v => v.readyState > 0 || v.currentSrc)?.pause()"


def is_port_open():
    try:
        with socket.create_connection(("localhost", CDP_PORT), timeout=1):
            return True
    except:
        return False


def browser_ws():
    try:
        with urllib.request.urlopen(f"http://localhost:{CDP_PORT}/json/version", timeout=2) as r:
            return json.loads(r.read()).get("webSocketDebuggerUrl")
    except:
        return None


def browser_cmd(method, params=None):
    ws_url = browser_ws()
    if not ws_url:
        return None
    try:
        ws = websocket.create_connection(ws_url, timeout=5)
        ws.send(json.dumps({"id": 1, "method": method, "params": params or {}}))
        result = json.loads(ws.recv())
        ws.close()
        return result.get("result")
    except:
        return None


def ensure_chrome():
    if is_port_open():
        return True
    os.makedirs(USER_DATA_DIR, exist_ok=True)
    proc = subprocess.Popen(
        [
            CHROME_APP,
            f"--remote-debugging-port={CDP_PORT}",
            f"--user-data-dir={USER_DATA_DIR}",
            "--remote-allow-origins=*",
            "--no-first-run",
            "--no-default-browser-check",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    with open(PID_FILE, "w") as f:
        f.write(str(proc.pid))
    for _ in range(20):
        time.sleep(0.5)
        if is_port_open():
            return True
    return False


def find_reels_tab():
    result = browser_cmd("Target.getTargets")
    if not result:
        return None
    for t in result.get("targetInfos", []):
        if t.get("type") == "page" and any(p in t.get("url", "") for p in PATTERNS):
            return t
    return None


def open_reels_tab():
    result = browser_cmd("Target.createTarget", {"url": DEFAULT_URL})
    if not result:
        return None
    # Wait for page to load
    for _ in range(10):
        time.sleep(1)
        tab = find_reels_tab()
        if tab:
            return tab
    return None


def get_debugger_url(target_id):
    """Attach to a target and get its WebSocket debugger URL."""
    result = browser_cmd("Target.attachToTarget", {"targetId": target_id, "flatten": True})
    if result:
        session_id = result.get("sessionId")
        if session_id:
            return session_id
    # Fallback: try HTTP list
    try:
        with urllib.request.urlopen(f"http://localhost:{CDP_PORT}/json/list", timeout=2) as r:
            for tab in json.loads(r.read()):
                if tab.get("id") == target_id:
                    return None  # will use ws_url directly
    except:
        pass
    return None


def ws_eval_target(target_id, js):
    """Execute JS in a target using a flat session."""
    ws_url = browser_ws()
    if not ws_url:
        return None
    try:
        ws = websocket.create_connection(ws_url, timeout=5)
        # Attach to target
        ws.send(json.dumps({"id": 1, "method": "Target.attachToTarget",
                            "params": {"targetId": target_id, "flatten": True}}))
        resp = json.loads(ws.recv())
        session_id = resp.get("result", {}).get("sessionId")
        if not session_id:
            ws.close()
            return None
        # Execute JS in the session
        ws.send(json.dumps({
            "id": 2,
            "method": "Runtime.evaluate",
            "sessionId": session_id,
            "params": {"expression": js},
        }))
        result = json.loads(ws.recv())
        ws.close()
        return result.get("result", {}).get("result", {}).get("value")
    except Exception as e:
        return None


def focus(app):
    subprocess.run(["osascript", "-e", f'tell application "{app}" to activate'], capture_output=True)


if not ensure_chrome():
    sys.exit(1)

tab = find_reels_tab() or open_reels_tab()
if not tab:
    sys.exit(1)

target_id = tab["targetId"]
ws_eval_target(target_id, PLAY_JS if ACTION == "play" else PAUSE_JS)

if ACTION == "play":
    focus("Google Chrome")
else:
    focus("iTerm2")
