#!/usr/bin/env python3
"""Chrome DevTools Protocol helper for the survey browser on a lab Pi (issue 55, PR 578).

Adapted from byu-vcl's .claude/skills/higgsfield/scripts/cdp.py. Talks to the Chromium that
~/survey-browser/br.sh started (DevTools on 127.0.0.1:9223, Xvfb display :91). It sends only
Runtime.evaluate, Page.navigate and Browser.close, never Runtime.enable or Page.enable, which some
bot checks can detect. Clicks and typing go through xdotool on the Xvfb display, as real X input.

    cdp.py go URL                  type URL into the omnibox (ctrl+L, type, Return), wait for load
    cdp.py wander [N]              N curved pointer moves across the page
    cdp.py scroll N                mouse-wheel N notches down (negative: up), with pointer moves
    cdp.py hclick SELECTOR [TEXT]  move the pointer there along a curved path and click
    cdp.py type TEXT...            type TEXT one key at a time, with human-like gaps
    cdp.py html                    outerHTML of the page
    cdp.py url                     current URL and title
    cdp.py nav URL                 load URL over CDP and wait for it to finish
    cdp.py text [N]                visible page text, e-mail addresses redacted, first N chars
    cdp.py inputs                  visible form fields (never their values)
    cdp.py clickables [FILTER]     visible buttons and links, with screen coordinates
    cdp.py box SELECTOR [TEXT]     screen center of the first visible match
    cdp.py click SELECTOR [TEXT]   move the X pointer there and click
    cdp.py type-stdin SELECTOR     click the field, type stdin's first line, check it landed;
                                   prints only the length and whether the value matches
    cdp.py key KEYS...             xdotool key, e.g. Return, ctrl+a
    cdp.py close                   Browser.close (clean shutdown; br.sh stop calls this)

Needs python3-websocket (apt). Nothing here prints what was typed.
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.request

import websocket

DEVTOOLS = "http://127.0.0.1:" + os.environ.get("BR_PORT", "9223")
DISPLAY = os.environ.get("BR_DISPLAY", ":91")
# An address can be split across elements (Higgsfield's code step shows the local part and
# "@domain" in separate spans), so innerText may hold it as "name\n@example.edu".
EMAIL_RE = re.compile(r"[^\s@<>()\"',;:/]+\s*@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
DOMAIN_RE = re.compile(r"(?<![\w/])@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def redact(s):
    return DOMAIN_RE.sub("<email>", EMAIL_RE.sub("<email>", s or ""))


def _get(path):
    with urllib.request.urlopen(DEVTOOLS + path, timeout=10) as r:
        return json.load(r)


def page_targets():
    return [t for t in _get("/json/list")
            if t.get("type") == "page" and not t.get("url", "").startswith(("devtools://", "chrome-extension://"))]


class CDP:
    def __init__(self, ws_url=None):
        if ws_url is None:
            pages = page_targets()
            if not pages:
                raise SystemExit("no page target; is the browser running? (br.sh status)")
            ws_url = pages[0]["webSocketDebuggerUrl"]
        # suppress_origin: Chromium refuses DevTools websockets that send an Origin header
        # unless --remote-allow-origins is set; sending none is allowed.
        self.ws = websocket.create_connection(ws_url, suppress_origin=True, timeout=60)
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
            except RuntimeError as e:  # context destroyed mid-navigation
                last = e
                time.sleep(0.5)
                continue
            if "exceptionDetails" in r:
                d = r["exceptionDetails"]
                msg = (d.get("exception") or {}).get("description") or d.get("text")
                raise RuntimeError(redact(str(msg))[:300])
            return r.get("result", {}).get("value")
        raise RuntimeError(f"evaluate kept failing: {last}")

    def call_js(self, fn, *args):
        """Evaluate a JS function expression with JSON-encoded arguments."""
        return self.eval(f"({fn})(...{json.dumps(list(args))})")

    def wait_loaded(self, timeout=60):
        t0 = time.time()
        while time.time() - t0 < timeout:
            try:
                if self.eval("document.readyState", retries=1) == "complete":
                    return True
            except RuntimeError:
                pass
            time.sleep(0.5)
        return False

    def navigate(self, url, timeout=60):
        self.call("Page.navigate", url=url)
        time.sleep(1.0)
        return self.wait_loaded(timeout)


# Screen offset of the page's viewport: Chromium's own frame (tab strip and toolbar) sits above it.
# No window manager runs on the Xvfb display, so the window stays at 0,0.
OFFSET_JS = """
const ox = window.screenX + (window.outerWidth - window.innerWidth) / 2;
const oy = window.screenY + (window.outerHeight - window.innerHeight);
"""

VISIBLE_JS = """
const visible = (e) => {
  const r = e.getBoundingClientRect(), s = getComputedStyle(e);
  return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && s.opacity !== '0';
};
"""

FIND_JS = """(sel, text) => {
""" + VISIBLE_JS + OFFSET_JS + """
  let els = [...document.querySelectorAll(sel)].filter(visible);
  if (text) {
    const t = text.trim().toLowerCase();
    const label = (e) => (e.innerText || e.value || e.getAttribute('aria-label') || e.getAttribute('title') || '').trim().toLowerCase();
    const exact = els.filter((e) => label(e) === t);
    els = exact.length ? exact : els.filter((e) => label(e).includes(t)).sort((a, b) => label(a).length - label(b).length);
  }
  const el = els[0];
  if (!el) return null;
  el.scrollIntoView({block: 'center', inline: 'center', behavior: 'instant'});
  const r = el.getBoundingClientRect();
  return {x: Math.round(ox + r.left + r.width / 2), y: Math.round(oy + r.top + r.height / 2),
          w: Math.round(r.width), h: Math.round(r.height), tag: el.tagName.toLowerCase()};
}"""

INPUTS_JS = """() => {
""" + VISIBLE_JS + OFFSET_JS + """
  return [...document.querySelectorAll('input, textarea, select, [contenteditable="true"]')].filter(visible).map((e) => {
    const r = e.getBoundingClientRect();
    return {tag: e.tagName.toLowerCase(), type: e.type || null, name: e.name || null, id: e.id || null,
            placeholder: e.placeholder || null, autocomplete: e.autocomplete || null,
            inputmode: e.inputMode || null, maxlength: e.maxLength > 0 ? e.maxLength : null,
            aria: e.getAttribute('aria-label'), filled: !!e.value,
            x: Math.round(ox + r.left + r.width / 2), y: Math.round(oy + r.top + r.height / 2)};
  });
}"""

CLICKABLES_JS = """(filter) => {
""" + VISIBLE_JS + OFFSET_JS + """
  const f = (filter || '').toLowerCase();
  return [...document.querySelectorAll('button, a, [role="button"], [role="menuitem"], [role="tab"]')].filter(visible).map((e) => {
    const r = e.getBoundingClientRect();
    const text = (e.innerText || e.getAttribute('aria-label') || e.getAttribute('title') || '').trim().replace(/\\s+/g, ' ').slice(0, 80);
    return {tag: e.tagName.toLowerCase(), text, href: e.getAttribute('href'), type: e.getAttribute('type'),
            x: Math.round(ox + r.left + r.width / 2), y: Math.round(oy + r.top + r.height / 2)};
  }).filter((c) => !f || c.text.toLowerCase().includes(f) || (c.href || '').toLowerCase().includes(f));
}"""


def xdo(*args, data=None):
    subprocess.run(["xdotool", *args], input=data, env=dict(os.environ, DISPLAY=DISPLAY), check=True)


def click_at(x, y):
    xdo("mousemove", "--sync", str(x), str(y))
    time.sleep(0.15)
    xdo("click", "1")


def find(cdp, selector, text=None):
    return cdp.call_js(FIND_JS, selector, text)


def click(cdp, selector, text=None):
    b = find(cdp, selector, text)
    if not b:
        return None
    time.sleep(0.3)  # let scrollIntoView settle
    b = find(cdp, selector, text)
    click_at(b["x"], b["y"])
    return b


def type_secret(cdp, selector, secret):
    """Click the field, clear it, type `secret` as X keystrokes. Returns True if the field's value
    equals `secret` afterwards. Nothing is printed or returned that contains the secret."""
    b = click(cdp, selector)
    if not b:
        return None
    time.sleep(0.3)
    xdo("key", "ctrl+a")
    xdo("key", "BackSpace")
    xdo("type", "--delay", "90", "--file", "-", data=secret.encode())
    time.sleep(0.3)
    value = cdp.call_js("(sel) => { const e = document.activeElement; return e && e.matches(sel) ? e.value : null; }",
                        selector)
    return value == secret


def browser_close():
    v = _get("/json/version")
    ws = websocket.create_connection(v["webSocketDebuggerUrl"], suppress_origin=True, timeout=10)
    ws.send(json.dumps({"id": 1, "method": "Browser.close"}))
    try:
        ws.recv()
    except Exception:
        pass


def omnibox_go(cdp, url, timeout=60):
    import random
    xdo("mousemove", "--sync", str(random.randint(500, 900)), str(random.randint(300, 600)))
    time.sleep(0.2)
    xdo("key", "ctrl+l")
    time.sleep(0.8)
    xdo("key", "ctrl+a")
    time.sleep(0.3)
    xdo("type", "--delay", "25", "--file", "-", data=url.encode())
    time.sleep(0.2)
    xdo("key", "Return")
    time.sleep(1.5)
    return cdp.wait_loaded(timeout)


def wheel(n):
    import random
    btn = "5" if n > 0 else "4"
    for _ in range(abs(n)):
        xdo("mousemove", "--sync", str(random.randint(400, 1000)), str(random.randint(250, 700)))
        xdo("click", btn)
        time.sleep(random.uniform(0.15, 0.45))


def human_move(x1, y1, steps=None):
    """Move the X pointer from where it is to (x1, y1) along a curved path, in small steps."""
    import random, math
    out = subprocess.run(["xdotool", "getmouselocation", "--shell"], capture_output=True, text=True,
                         env=dict(os.environ, DISPLAY=DISPLAY)).stdout
    loc = dict(l.split("=") for l in out.split() if "=" in l)
    x0, y0 = int(loc.get("X", 700)), int(loc.get("Y", 450))
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = steps or max(12, int(dist / 18))
    cx = (x0 + x1) / 2 + random.uniform(-0.25, 0.25) * dist
    cy = (y0 + y1) / 2 + random.uniform(-0.25, 0.25) * dist
    for i in range(1, steps + 1):
        t = i / steps
        t = t * t * (3 - 2 * t)
        x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1 + random.uniform(-1.2, 1.2)
        y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1 + random.uniform(-1.2, 1.2)
        xdo("mousemove", str(int(x)), str(int(y)))
        time.sleep(random.uniform(0.008, 0.022))
    xdo("mousemove", str(int(x1)), str(int(y1)))


def wander(n=4):
    import random
    for _ in range(n):
        human_move(random.randint(150, 1300), random.randint(150, 800))
        time.sleep(random.uniform(0.2, 0.9))


def human_click(cdp, selector, text=None):
    b = find(cdp, selector, text)
    if not b:
        return None
    time.sleep(0.4)
    b = find(cdp, selector, text)
    import random
    human_move(b["x"] + random.randint(-b["w"] // 5, b["w"] // 5), b["y"] + random.randint(-b["h"] // 5, b["h"] // 5))
    time.sleep(random.uniform(0.1, 0.35))
    xdo("click", "1")
    return b


def human_type(s):
    import random
    for ch in s:
        xdo("type", "--delay", "0", "--", ch)
        time.sleep(random.uniform(0.06, 0.22))


def main(argv):
    if not argv:
        print(__doc__, file=sys.stderr)
        return 1
    cmd, args = argv[0], argv[1:]
    if cmd == "close":
        browser_close()
        return 0
    if cmd == "key":
        xdo("key", *args)
        return 0
    if cmd == "wander":
        wander(int(args[0]) if args else 4)
        return 0
    if cmd == "type":
        human_type(" ".join(args))
        return 0
    if cmd == "scroll":
        wheel(int(args[0]))
        return 0
    cdp = CDP()
    if cmd == "go":
        ok = omnibox_go(cdp, args[0])
        print(("loaded " if ok else "still loading ") + redact(cdp.eval("location.href")))
        return 0
    if cmd == "hclick":
        b = human_click(cdp, args[0], args[1] if len(args) > 1 else None)
        print(json.dumps(b) if b else "not found")
        return 0 if b else 3
    if cmd == "html":
        sys.stdout.write(cdp.eval("document.documentElement.outerHTML") or "")
        return 0
    if cmd == "url":
        print(redact(cdp.eval("location.href")))
        print(redact(cdp.eval("document.title")))
    elif cmd == "nav":
        ok = cdp.navigate(args[0])
        print(("loaded " if ok else "still loading ") + redact(cdp.eval("location.href")))
    elif cmd == "text":
        n = int(args[0]) if args else 3000
        print(redact(cdp.eval("document.body ? document.body.innerText : ''"))[:n])
    elif cmd == "inputs":
        for i in cdp.call_js(INPUTS_JS):
            print(json.dumps(i))
    elif cmd == "clickables":
        for c in cdp.call_js(CLICKABLES_JS, args[0] if args else ""):
            c["text"] = redact(c["text"])
            c["href"] = redact(c["href"] or "") or None
            print(json.dumps(c))
    elif cmd == "box":
        print(json.dumps(find(cdp, args[0], args[1] if len(args) > 1 else None)))
    elif cmd == "click":
        b = click(cdp, args[0], args[1] if len(args) > 1 else None)
        print(json.dumps(b) if b else "not found")
        return 0 if b else 3
    elif cmd == "type-stdin":
        secret = sys.stdin.readline().rstrip("\r\n")
        if not secret:
            print("nothing on stdin", file=sys.stderr)
            return 2
        ok = type_secret(cdp, args[0], secret)
        print(f"typed {len(secret)} chars into {args[0]}; value matches: {ok}")
        return 0 if ok else 4
    else:
        print(f"unknown command {cmd}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
