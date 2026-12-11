#!/usr/bin/env python3
"""CDP + xdotool helper for the throwaway research browser that pibrowse.sh starts on the Pi.

Adapted from .claude/skills/higgsfield/scripts/cdp.py, but pointed at DevTools 127.0.0.1:9223
and display :91. Sends only Runtime.evaluate, Page.navigate and Browser.close (no
Runtime.enable). Clicks, scrolling and typing are real X input through xdotool.

    pibrowse.py nav URL              load URL, wait for it, print the final URL and title
    pibrowse.py text [N]             visible page text (first N chars, default 20000)
    pibrowse.py links [FILTER]       visible links (text and href) whose text or href has FILTER
    pibrowse.py click SELECTOR [TXT] move the pointer onto the first visible match and click
    pibrowse.py scroll [CLICKS]      mouse-wheel down over the page centre (default 10)
    pibrowse.py type TEXT            xdotool type TEXT (search boxes only; never secrets)
    pibrowse.py key KEYS...          xdotool key
    pibrowse.py shot OUT.png         screenshot of the page area (browser toolbar cropped off)
    pibrowse.py eval JS              evaluate a read-only JS expression and print the result
    pibrowse.py transcript           YouTube watch page: open "Show transcript", print the segments
    pibrowse.py close                Browser.close
"""
import json
import os
import subprocess
import sys
import time
import urllib.request

import websocket

DEVTOOLS = "http://127.0.0.1:9223"
DISPLAY = ":91"


def _get(path):
    with urllib.request.urlopen(DEVTOOLS + path, timeout=10) as r:
        return json.load(r)


class CDP:
    def __init__(self):
        pages = [t for t in _get("/json/list") if t.get("type") == "page"
                 and not t.get("url", "").startswith(("devtools://", "chrome-extension://"))]
        if not pages:
            raise SystemExit("no page target")
        self.ws = websocket.create_connection(pages[0]["webSocketDebuggerUrl"], suppress_origin=True, timeout=90)
        self.n = 0

    def call(self, method, **params):
        self.n += 1
        mid = self.n
        self.ws.send(json.dumps({"id": mid, "method": method, "params": params}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error'].get('message')}")
                return msg.get("result", {})

    def eval(self, expr, retries=20):
        last = None
        for _ in range(retries):
            try:
                r = self.call("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=True)
            except RuntimeError as e:
                last = e
                time.sleep(0.5)
                continue
            if "exceptionDetails" in r:
                d = r["exceptionDetails"]
                raise RuntimeError(str((d.get("exception") or {}).get("description") or d.get("text"))[:300])
            return r.get("result", {}).get("value")
        raise RuntimeError(f"evaluate kept failing: {last}")

    def wait_loaded(self, timeout=90):
        t0 = time.time()
        while time.time() - t0 < timeout:
            try:
                if self.eval("document.readyState", retries=1) == "complete":
                    return True
            except RuntimeError:
                pass
            time.sleep(0.5)
        return False


OFFSET_JS = """
const ox = window.screenX + (window.outerWidth - window.innerWidth) / 2;
const oy = window.screenY + (window.outerHeight - window.innerHeight);
const visible = (e) => { const r = e.getBoundingClientRect(), s = getComputedStyle(e);
  return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
"""

FIND_JS = """(sel, text) => {""" + OFFSET_JS + """
  let els = [...document.querySelectorAll(sel)].filter(visible);
  if (text) {
    const t = text.trim().toLowerCase();
    const label = (e) => (e.innerText || e.getAttribute('aria-label') || e.getAttribute('title') || '').trim().toLowerCase();
    const exact = els.filter((e) => label(e) === t);
    els = exact.length ? exact : els.filter((e) => label(e).includes(t)).sort((a, b) => label(a).length - label(b).length);
  }
  const el = els[0];
  if (!el) return null;
  el.scrollIntoView({block: 'center', inline: 'center', behavior: 'instant'});
  const r = el.getBoundingClientRect();
  return {x: Math.round(ox + r.left + r.width / 2), y: Math.round(oy + r.top + r.height / 2), tag: el.tagName.toLowerCase()};
}"""

LINKS_JS = """(f) => {""" + OFFSET_JS + """
  f = (f || '').toLowerCase();
  return [...document.querySelectorAll('a[href]')].filter(visible).map((a) => ({
    text: (a.innerText || a.getAttribute('aria-label') || '').trim().replace(/\\s+/g, ' ').slice(0, 160), href: a.href}))
    .filter((l) => !f || l.text.toLowerCase().includes(f) || l.href.toLowerCase().includes(f));
}"""


def xdo(*args):
    subprocess.run(["xdotool", *args], env=dict(os.environ, DISPLAY=DISPLAY), check=True)


def main(argv):
    if not argv:
        print(__doc__, file=sys.stderr)
        return 1
    cmd, args = argv[0], argv[1:]
    if cmd == "close":
        v = _get("/json/version")
        ws = websocket.create_connection(v["webSocketDebuggerUrl"], suppress_origin=True, timeout=10)
        ws.send(json.dumps({"id": 1, "method": "Browser.close"}))
        return 0
    if cmd == "key":
        xdo("key", *args)
        return 0
    if cmd == "type":
        xdo("type", "--delay", "60", args[0])
        return 0
    if cmd == "scroll":
        n = int(args[0]) if args else 10
        xdo("mousemove", "--sync", "640", "500")
        for _ in range(n):
            xdo("click", "5")
            time.sleep(0.12)
        time.sleep(1.0)
        return 0
    if cmd == "shot":
        # 87 px of tab strip and toolbar sit above the page (no window manager on the display).
        subprocess.run(["import", "-window", "root", "-crop", "1280x813+0+87", "+repage", args[0]],
                       env=dict(os.environ, DISPLAY=DISPLAY), check=True)
        print(args[0])
        return 0
    cdp = CDP()
    if cmd == "nav":
        cdp.call("Page.navigate", url=args[0])
        time.sleep(1.5)
        ok = cdp.wait_loaded()
        time.sleep(1.5)
        print(("loaded " if ok else "still loading ") + str(cdp.eval("location.href")))
        print(cdp.eval("document.title"))
    elif cmd == "text":
        n = int(args[0]) if args else 20000
        print((cdp.eval("document.body ? document.body.innerText : ''") or "")[:n])
    elif cmd == "eval":
        v = cdp.eval(args[0])
        print(v if isinstance(v, str) else json.dumps(v))
    elif cmd == "transcript":
        # Expand the description, then click its "Show transcript" button with the X pointer.
        for sel, txt in (("#description-inline-expander #expand", None),
                         ("ytd-video-description-transcript-section-renderer button", "transcript")):
            b = cdp.eval(f"({FIND_JS})({json.dumps(sel)}, {json.dumps(txt)})")
            if not b:
                print(f"not found: {sel}", file=sys.stderr)
                continue
            time.sleep(0.5)
            b = cdp.eval(f"({FIND_JS})({json.dumps(sel)}, {json.dumps(txt)})")
            xdo("mousemove", "--sync", str(b["x"]), str(b["y"]))
            time.sleep(0.3)
            xdo("click", "1")
            time.sleep(2.5)
        js = ("[...document.querySelectorAll('ytd-transcript-segment-renderer, transcript-segment-view-model')]"
              ".map(e => e.innerText.replace(/\\s+/g, ' ').trim()).join('\\n')")
        for _ in range(20):
            t = cdp.eval(js)
            if t:
                break
            time.sleep(1)
        print(t or "")
    elif cmd == "links":
        for l in cdp.eval(f"({LINKS_JS})({json.dumps(args[0] if args else '')})"):
            print(json.dumps(l))
    elif cmd == "click":
        b = cdp.eval(f"({FIND_JS})({json.dumps(args[0])}, {json.dumps(args[1] if len(args) > 1 else None)})")
        if not b:
            print("not found")
            return 3
        time.sleep(0.4)
        b = cdp.eval(f"({FIND_JS})({json.dumps(args[0])}, {json.dumps(args[1] if len(args) > 1 else None)})")
        xdo("mousemove", "--sync", str(b["x"]), str(b["y"]))
        time.sleep(0.2)
        xdo("click", "1")
        print(json.dumps(b))
    else:
        print(__doc__, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
