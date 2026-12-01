#!/usr/bin/env python3
"""Drives the rented GPU computer's browser desktop (noVNC) from the runner's own Chrome.

Higgsfield's agent can put a Linux desktop with a browser on the rented computer and expose it through a tunnel
behind a login (see ../README.md). This opens that page in a headless Chrome on the runner and sends it clicks
and keys, so anything typed goes to the rented computer's desktop and nowhere else: not to the Supercomputer chat
and not to the Pi. First used 2026-11-30 (issue 444).

    google-chrome --headless=new --no-sandbox --remote-debugging-port=9333 --user-data-dir=/tmp/work/vnc/profile \
        --window-size=1920,1080 about:blank &
    # put the desktop's address in ./url, its password in ./pass and its login name in ./user (default "unreal"),
    # mode 600, beside a working copy of this script outside the repo. None of them belongs in the repo.
    python desktop.py open                 open the desktop (address and password read from the files, never printed)
    python desktop.py shot NAME            screenshot to shots/NAME.png with e-mail-like text blacked out
    python desktop.py pclick X Y           left click at screenshot pixel X, Y
    python desktop.py click X Y            left click at remote-desktop pixel X, Y (1920 x 1080)
    python desktop.py key KEY              e.g. Enter, Tab, Control+l
    python desktop.py type 'text'          type plain text (not for secrets)
    python desktop.py typeenv NAME         type the value of environment variable NAME (a secret); prints its length only
    python desktop.py totp                 type the current Epic authenticator code; prints nothing

Screenshots: every one is read with tesseract first, and any word that looks like an e-mail address or matches a
part of EPIC_EMAIL is blacked out before the picture is saved. Never take one while a password field is showing its
text. Needs playwright (pip), tesseract and Pillow on the runner. Delete ./pass when the computer is stopped.

**If the sign-in page shows a human check ("Verify you are human"), stop.** Do not click it. On 2026-11-30 Epic
showed one to the rented computer and did not show one to the Pi's BYU address; see ../README.md for the options.
"""
import base64, hashlib, hmac, os, re, struct, subprocess, sys, time
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1920, 1080


def page(pw):
    b = pw.chromium.connect_over_cdp("http://127.0.0.1:9333")
    ctx = b.contexts[0]
    pg = ctx.pages[0] if ctx.pages else ctx.new_page()
    return b, pg


def canvas_xy(pg, x, y):
    box = pg.evaluate("""() => { const c = document.querySelector('canvas'); const r = c.getBoundingClientRect();
        return {x: r.left, y: r.top, w: r.width, h: r.height, cw: c.width, ch: c.height}; }""")
    return box["x"] + x * box["w"] / box["cw"], box["y"] + y * box["h"] / box["ch"], box


def redact(src, dst):
    """Black out anything that reads like an e-mail address or matches the Epic e-mail's parts."""
    from PIL import Image, ImageDraw
    im = Image.open(src).convert("RGB")
    email = os.environ.get("EPIC_EMAIL", "").lower()
    parts = [p for p in re.split(r"[@.]", email) if len(p) >= 4]
    tsv = subprocess.run(["tesseract", src, "stdout", "--psm", "11", "tsv"], capture_output=True, text=True).stdout
    d = ImageDraw.Draw(im)
    n = 0
    for line in tsv.splitlines()[1:]:
        c = line.split("\t")
        if len(c) < 12:
            continue
        word = c[11].strip().lower()
        if not word:
            continue
        if "@" in word or any(p in word or (len(word) >= 5 and word in p) for p in parts):
            x, y, w, h = (int(v) for v in c[6:10])
            d.rectangle((x - 60, y - 6, x + w + 60, y + h + 6), fill=(0, 0, 0))
            n += 1
    im.save(dst)
    return n


def main():
    cmd, args = sys.argv[1], sys.argv[2:]
    with sync_playwright() as pw:
        b, pg = page(pw)
        if cmd == "open":
            url = open(os.path.join(HERE, "url")).read().strip()
            pw_ = open(os.path.join(HERE, "pass")).read().strip()
            uf = os.path.join(HERE, "user")              # the desktop's login name, if not "unreal"
            user = open(uf).read().strip() if os.path.exists(uf) else "unreal"
            pg.set_viewport_size({"width": W, "height": H})
            # basic auth through the browser context, never in the URL (an error message would print the URL)
            pg.context.set_extra_http_headers({"Authorization": "Basic " + base64.b64encode(("%s:%s" % (user, pw_)).encode()).decode()})
            try:
                pg.goto(url, wait_until="domcontentloaded", timeout=60000)
            except Exception as e:
                sys.exit("open failed: " + str(e).replace(pw_, "<pass>").splitlines()[0][:200])
            time.sleep(6)
            print("opened; canvases:", pg.evaluate("document.querySelectorAll('canvas').length"))
        elif cmd == "shot":
            os.makedirs(os.path.join(HERE, "shots"), exist_ok=True)
            raw = os.path.join(HERE, "raw.png")
            pg.screenshot(path=raw)
            dst = os.path.join(HERE, "shots", args[0] + ".png")
            n = redact(raw, dst)
            os.remove(raw)
            print(dst, "(%d regions blacked out)" % n)
        elif cmd == "click":
            x, y, box = canvas_xy(pg, float(args[0]), float(args[1]))
            pg.mouse.click(x, y)
            print("clicked", args[0], args[1])
        elif cmd == "pclick":                    # at screenshot (page) pixel X, Y
            pg.mouse.click(float(args[0]), float(args[1]))
            print("clicked page", args[0], args[1])
        elif cmd == "key":
            pg.keyboard.press(args[0])
        elif cmd == "type":
            pg.keyboard.type(args[0], delay=40)
        elif cmd == "typeenv":
            v = os.environ[args[0]]
            pg.keyboard.type(v, delay=70)
            print("typed %d characters" % len(v))
        elif cmd == "totp":
            seed = os.environ["EPIC_TOTP_SEED"].replace(" ", "")
            k = base64.b32decode(seed.upper() + "=" * (-len(seed) % 8))
            left = 30 - int(time.time()) % 30
            if left < 6:                       # do not type a code that is about to expire
                time.sleep(left + 1)
            h = hmac.new(k, struct.pack(">Q", int(time.time()) // 30), hashlib.sha1).digest()
            o = h[-1] & 15
            code = "%06d" % ((struct.unpack(">I", h[o:o + 4])[0] & 0x7FFFFFFF) % 1000000)
            pg.keyboard.type(code, delay=90)
        else:
            sys.exit("unknown command")


main()
