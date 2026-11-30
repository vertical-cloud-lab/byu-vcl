#!/usr/bin/env python3
"""Screenshot of the Higgsfield display with the account's identity blacked out.

    python3 ~/higgsfield/shot.py OUT.png [--crop WxH+X+Y]
    printf '%s\\n' "$HIGGSFIELD_EMAIL" | ssh ... 'python3 ~/higgsfield/shot.py --needles-stdin OUT.png'

Blacks out, in screen coordinates: any text on the page that looks like an e-mail address,
including one split across elements (Higgsfield's code step shows the local part and "@domain"
in separate spans, which a per-text-node check misses), every filled-in text field (so a
half-filled sign-in form never shows), every password field, and, with --needles-stdin, any
text containing a line read from stdin. If a line is an e-mail address, its local part and its
"@domain" are used as needles too, which catches a display name derived from it. Then crops if
asked.

This only sees the DOM. It can't see text drawn inside images, canvases or cross-origin
iframes, so look at the result before posting it: this repo is public.
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import CDP, DISPLAY, OFFSET_JS  # noqa: E402

RECTS_JS = """(needles) => {
""" + OFFSET_JS + """
  const re = /[^\\s@<>()"',;:\\/]+@[a-z0-9.-]+\\.[a-z]{2,}/i;
  const dom = /(^|[^\\w\\/])@[a-z0-9.-]+\\.[a-z]{2,}/i;
  const low = needles.map((s) => s.toLowerCase()).filter((s) => s.length >= 3);
  const hit = (t) => re.test(t) || dom.test(t) || low.some((s) => t.toLowerCase().includes(s));
  const squeeze = (t) => (t || '').replace(/\\s+/g, '');
  const out = [];
  const push = (b) => { if (b.width > 0 && b.height > 0) out.push([b.left + ox, b.top + oy, b.right + ox, b.bottom + oy]); };
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = walk.nextNode());) {
    if (n.textContent && n.textContent.trim() && hit(n.textContent)) {
      const r = document.createRange();
      r.selectNodeContents(n);
      for (const b of r.getClientRects()) push(b);
    }
  }
  // The smallest element whose text, with layout whitespace removed, holds a whole address.
  const whole = (t) => re.test(t) || low.some((s) => t.toLowerCase().includes(s.replace(/\\s+/g, '')));
  for (const el of document.body.querySelectorAll('*')) {
    const t = squeeze(el.textContent);
    if (!t || t.length > 2000 || !whole(t)) continue;
    if ([...el.children].some((ch) => whole(squeeze(ch.textContent)))) continue;
    push(el.getBoundingClientRect());
  }
  for (const e of document.querySelectorAll('input, textarea')) {
    if (e.type === 'password' || (e.value && e.type !== 'hidden' && e.type !== 'checkbox' && e.type !== 'radio')) {
      push(e.getBoundingClientRect());
    }
  }
  return out;
}"""


def main(argv):
    needles = []
    if "--needles-stdin" in argv:
        argv.remove("--needles-stdin")
        for line in sys.stdin.read().splitlines():
            line = line.strip()
            if line:
                needles.append(line)
                if "@" in line:
                    local, domain = line.split("@", 1)
                    needles += [local, "@" + domain]
    crop = None
    if "--crop" in argv:
        i = argv.index("--crop")
        crop = argv[i + 1]
        del argv[i:i + 2]
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 1
    out = argv[0]
    rects = CDP().call_js(RECTS_JS, needles)
    raw = out + ".raw.png"
    subprocess.run(["import", "-window", "root", raw], env=dict(os.environ, DISPLAY=DISPLAY), check=True)
    cmd = ["magick", raw, "-fill", "black"]
    pad = 4
    for x0, y0, x1, y1 in rects:
        cmd += ["-draw", f"rectangle {int(x0) - pad},{int(y0) - pad} {int(x1) + pad},{int(y1) + pad}"]
    if crop:
        cmd += ["-crop", crop, "+repage"]
    cmd.append(out)
    subprocess.run(cmd, check=True)
    os.remove(raw)
    print(json.dumps({"file": out, "redacted_boxes": len(rects)}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
