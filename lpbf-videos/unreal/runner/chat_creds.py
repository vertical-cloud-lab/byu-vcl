#!/usr/bin/env python3
"""Reads the rented computer's 'Browser desktop' and 'Results' links and their logins out of the Supercomputer chat
(open in the browser on the Pi) into mode-600 files beside this script: url, user, pass and results_url,
results_user, results_pass. Prints only what was found and lengths, never a value.

Run a working copy of this from a folder outside the repository, with hfx.sh's environment (CUBXL_PI_*). It expects
the agent's reply to hold, for each link, a line like:  Browser desktop: <link> - login NAME, password WORD
which is what box/AGENT.md step 2 asks for. The links are anchors in the page, so their addresses are taken from
the anchors' href and the logins from the text around them. If several rentals are in the chat, the last wins.
"""
import json, os, re, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("LPBF_REPO", "/home/runner/work/byu-vcl/byu-vcl")
JS = """JSON.stringify([...document.querySelectorAll('a[href*="trycloudflare.com"]')].map((a) => {
  let e = a; let t = '';
  for (let i = 0; i < 4 && e; i++) { t = e.innerText || ''; if (/password/i.test(t)) break; e = e.parentElement; }
  return {href: a.href, ctx: t.slice(0, 600)};
}))"""
out = subprocess.run(["bash", "-c", "source %s/lpbf-videos/unreal/runner/hfx.sh && hfx js \"$JS\"" % REPO],
                     capture_output=True, text=True, timeout=120, env=dict(os.environ, JS=JS)).stdout.strip()
items = json.loads(out)
print("tunnel links in the chat:", len(items))


def write(name, value):
    fd = os.open(os.path.join(HERE, name), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(value)


got = {}
for it in items:
    ctx = it["ctx"]
    label = re.sub(r"^https?://", "", it["href"]).split("/")[0].split(".")[0]
    i = ctx.find(label)
    seg = ctx[max(0, i - 40): i + 250] if i >= 0 else ctx
    kind = "desktop" if re.search(r"browser desktop", seg[:60], re.I) else ("results" if re.search(r"results", seg[:60], re.I) else None)
    m = re.search(r"login\s+([^\s,;]+)\s*,?\s*password\s+([^\s,;]+)", seg[seg.find(label) if label in seg else 0:], re.I)
    if kind and m:
        got[kind] = (it["href"], m.group(1), m.group(2).rstrip("."))
for kind, (href, user, pw) in got.items():
    pre = "" if kind == "desktop" else "results_"
    write(pre + "url", href)
    write(pre + "user", user)
    write(pre + "pass", pw)
    print("%s: link yes, login %d characters, password %d characters" % (kind, len(user), len(pw)))
if not got:
    print("nothing labelled found")
