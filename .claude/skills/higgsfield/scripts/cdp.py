#!/usr/bin/env python3
"""Small Chrome DevTools Protocol helper for the Higgsfield browser on the CubXL Pi.

Talks to the Chromium that ~/higgsfield/hf.sh started (DevTools on 127.0.0.1:9222). It sends
only Runtime.evaluate, Page.navigate and Browser.close, never Runtime.enable or Page.enable,
which some bot checks can detect. Clicks and typing go through xdotool on the Xvfb display,
as real X input.

    cdp.py url                     current URL and title
    cdp.py nav URL                 load URL and wait for it to finish
    cdp.py text [N]                visible page text, e-mail addresses redacted, first N chars
    cdp.py inputs                  visible form fields (never their values)
    cdp.py clickables [FILTER]     visible buttons and links, with screen coordinates
    cdp.py box SELECTOR [TEXT]     screen centre of the first visible match
    cdp.py click SELECTOR [TEXT]   move the X pointer there and click
    cdp.py type-stdin SELECTOR     click the field, type stdin's first line, check it landed;
                                   prints only the length and whether the value matches
    cdp.py key KEYS...             xdotool key, e.g. Return, ctrl+a
    cdp.py close                   Browser.close (clean shutdown; hf.sh stop calls this)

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

DEVTOOLS = "http://127.0.0.1:9222"
DISPLAY = os.environ.get("HF_DISPLAY", ":90")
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
                raise SystemExit("no page target; is the browser running? (hf.sh status)")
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
    cdp = CDP()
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
