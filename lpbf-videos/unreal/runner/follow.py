#!/usr/bin/env python3
"""Follows box/chain.sh on the rented computer over the results server (results.sh beside this script), for both
lanes: the default one and lane b.    follow.py MAX_SECONDS [LAST_SCENE_OF_THE_DEFAULT_LANE]

Prints one line whenever a chain's last log line or the set of running steps changes, with each render's frame
count and seconds per frame, and stops when both lanes say ALL DONE, when a chain says STOPPED with nothing left
running, or at the time limit. Needs logs/ linked into the results folder (see results.sh)."""
import re, subprocess, sys, time, os
HERE = os.path.dirname(os.path.abspath(__file__))
limit = int(sys.argv[1]); t0 = time.time(); last = None; hist = {}
LAST_A = sys.argv[2] if len(sys.argv) > 2 else "video4a_powder"
TMP = os.path.join(HERE, "_follow.txt")
def get(p):
    r = subprocess.run([os.path.join(HERE, "results.sh"), p, TMP], capture_output=True, text=True)
    try:
        return open(TMP, errors="replace").read() if r.returncode == 0 else ""
    except Exception:
        return ""
while True:
    lg = get("logs/chain.log"); st = get("status.txt"); dg = get("diag.txt")
    lines = [l for l in lg.splitlines() if re.search(r"chain(\[\w+\])?:", l)]
    la = [l for l in lines if "chain:" in l]; lb = [l for l in lines if "chain[b]:" in l]
    frames = dict((k, int(v)) for k, v in re.findall(r"frames (\S+): (\d+)", st))
    running = re.findall(r"^(\S+): RUNNING", st, re.M)
    now = time.time(); rates = []
    for r in running:
        if r.startswith("render_"):
            n = r[len("render_"):]; c = frames.get(n, 0)
            h = hist.setdefault(n, [])
            if not h or h[-1][1] != c: h.append((now, c))
            if len(h) >= 2 and h[-1][1] > h[0][1] and h[0][1] > 0:
                rates.append("%s %d fr, %.2f s/fr" % (n, c, (h[-1][0] - h[0][0]) / (h[-1][1] - h[0][1])))
            else:
                rates.append("%s %d fr" % (n, c))
    gpu = (re.search(r"^(\d+ %, \d+ MiB)", dg, re.M) or [None, "?"])[1] if dg else "?"
    load = (re.search(r"^([\d.]+ [\d.]+ [\d.]+) \d+/\d+", dg, re.M) or [None, "?"])[1] if dg else "?"
    key = (la[-1] if la else "", lb[-1] if lb else "", tuple(sorted(running)))
    if key != last:
        print(time.strftime("%H:%M:%S", time.gmtime()), "| A:", (la[-1][11:95] if la else "-"), "| B:", (lb[-1][11:95] if lb else "-"), "| gpu", gpu, "|", "; ".join(rates), flush=True)
        last = key
    stopped = [l for l in lines[-6:] if "STOPPED" in l]
    done_a = any("ALL DONE" in l and LAST_A in l for l in la); done_b = any("ALL DONE" in l for l in lb)
    if stopped and not running:
        print("STOPPED:", stopped[-1]); break
    if done_a and done_b:
        print("BOTH LANES DONE"); break
    if time.time() - t0 > limit:
        print(time.strftime("%H:%M:%S", time.gmtime()), "(time limit) running:", running, "|", "; ".join(rates), "| gpu", gpu); break
    time.sleep(15)
