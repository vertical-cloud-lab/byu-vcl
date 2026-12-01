#!/usr/bin/env python3
"""Waits until Higgsfield's agent has finished its turn in the Supercomputer chat open on the Pi (no 'Working for'
line near the end of the page), then prints the chat from MARK on, with links, tunnel hosts, long tokens and
passwords masked.    agent_wait.py MAX_SECONDS ['MARK']"""
import os, re, subprocess, sys, time
REPO = os.environ.get("LPBF_REPO", "/home/runner/work/byu-vcl/byu-vcl")
limit = int(sys.argv[1])
mark = sys.argv[2] if len(sys.argv) > 2 else None
JS = "(() => { const m = document.querySelector('main') || document.body; return m.innerText; })()"


def text():
    return subprocess.run(["bash", "-c", "source %s/lpbf-videos/unreal/runner/hfx.sh && hfx js \"$JS\"" % REPO],
                          capture_output=True, text=True, timeout=120, env=dict(os.environ, JS=JS)).stdout


def mask(t):
    t = re.sub(r"https?://\S+", "<url>", t)
    t = re.sub(r"[A-Za-z0-9-]+\.trycloudflare\.com", "<tunnel-host>", t)
    t = re.sub(r"[A-Za-z0-9_%+/=-]{40,}", "<long>", t)
    t = re.sub(r"(?i)(pass(word)?)(\s*[:=]\s*|\s+is\s+|\s+)\S+", r"\1\3<masked>", t)
    return t


t0 = time.time()
while True:
    t = text()
    if t.strip() and re.search(r"Working for \d", t[-700:]) is None:
        break
    if time.time() - t0 > limit:
        print("STILL WORKING after %d s" % limit)
        break
    time.sleep(15)
i = t.rfind(mark) if mark else -1
body = t[i:] if i >= 0 else t[-2500:]
j = body.find("Ask Supercomputer anything. Type")
if j > 0:
    body = body[:j]
print(mask("\n".join(l for l in body.splitlines() if l.strip()))[-3500:])
print(time.strftime("%H:%M:%S", time.gmtime()))
