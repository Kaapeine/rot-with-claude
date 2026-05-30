#!/usr/bin/env python3
"""Background watcher: detects reel end and sends Down Arrow via CDP to advance."""

import json, time, os, sys, signal, urllib.request
import websocket

CDP_PORT = 9222
PATTERNS = ["youtube.com/shorts", "instagram.com/reels", "tiktok.com"]
PID_FILE = "/tmp/reels-watcher.pid"

with open(PID_FILE, "w") as f:
    f.write(str(os.getpid()))


def cleanup(*_):
    try:
        os.remove(PID_FILE)
    except:
        pass
    sys.exit(0)


signal.signal(signal.SIGTERM, cleanup)
signal.signal(signal.SIGINT, cleanup)


def browser_ws_url():
    try:
        with urllib.request.urlopen(f"http://localhost:{CDP_PORT}/json/version", timeout=2) as r:
            return json.loads(r.read()).get("webSocketDebuggerUrl")
    except:
        return None


def find_reels_target():
    ws_url = browser_ws_url()
    if not ws_url:
        return None
    try:
        ws = websocket.create_connection(ws_url, timeout=3)
        ws.send(json.dumps({"id": 1, "method": "Target.getTargets"}))
        result = json.loads(ws.recv())
        ws.close()
        for t in result.get("result", {}).get("targetInfos", []):
            if t.get("type") == "page" and any(p in t.get("url", "") for p in PATTERNS):
                return t
    except:
        pass
    return None


def with_session(target_id, fn):
    ws_url = browser_ws_url()
    if not ws_url:
        return None
    try:
        ws = websocket.create_connection(ws_url, timeout=3)
        ws.send(json.dumps({"id": 1, "method": "Target.attachToTarget",
                            "params": {"targetId": target_id, "flatten": True}}))
        resp = json.loads(ws.recv())
        session_id = resp.get("result", {}).get("sessionId")
        if not session_id:
            ws.close()
            return None
        result = fn(ws, session_id)
        ws.close()
        return result
    except:
        return None


def ws_eval(ws, session_id, js):
    ws.send(json.dumps({"id": 2, "method": "Runtime.evaluate",
                        "sessionId": session_id, "params": {"expression": js}}))
    r = json.loads(ws.recv())
    return r.get("result", {}).get("result", {}).get("value")


def send_down_arrow(ws, session_id):
    for i, event_type in enumerate(["keyDown", "keyUp"], start=3):
        ws.send(json.dumps({
            "id": i,
            "method": "Input.dispatchKeyEvent",
            "sessionId": session_id,
            "params": {
                "type": event_type,
                "key": "ArrowDown",
                "code": "ArrowDown",
                "keyCode": 40,
                "windowsVirtualKeyCode": 40,
            },
        }))
        ws.recv()


while True:
    time.sleep(1)
    target = find_reels_target()
    if not target:
        continue

    def check_and_advance(ws, session_id):
        val = ws_eval(ws, session_id, "window._reelsShouldAdvance ? 'true' : 'false'")
        if val == "true":
            ws_eval(ws, session_id, "window._reelsShouldAdvance = false")
            time.sleep(0.15)
            send_down_arrow(ws, session_id)

    with_session(target["targetId"], check_and_advance)
