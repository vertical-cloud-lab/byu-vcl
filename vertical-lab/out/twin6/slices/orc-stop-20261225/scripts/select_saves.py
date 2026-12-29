#!/usr/bin/env python3
"""ORC session 427-51741765495: pick kept saves from an unhashed twin_archive.py inventory, hash them (8 threads),
and write a hashed inventory for twin_archive.py pack.
  select_saves.py IN.json OUT.json newest PLAN..           each run's newest kept save
  select_saves.py IN.json OUT.json spaced K PLAN..         K saves a run, evenly spaced (newest and oldest included)
  select_saves.py IN.json OUT.json after MANIFEST.. -- PLAN..   each run's kept saves newer than any in the manifests
A run is (plan, job, run id); a kept save's arc is <plan>/job-<k>/checkpoints/<run>/<UTC stamp>.ckpt.xz."""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path.home() / "vcl_hpc" / "orc-sif" / "hpc" / "byu_rc"))
import twin_archive as TA
inv = json.load(open(sys.argv[1])); mode = sys.argv[3]; rest = sys.argv[4:]
k = None; seen = set()
if mode == "spaced":
    k = int(rest[0]); rest = rest[1:]
if mode == "after":
    i = rest.index("--"); mans, rest = rest[:i], rest[i + 1:]
    import csv
    for m in mans:
        for r in csv.DictReader(open(m)):
            seen.add(r["file"])
plans = set(rest)
runs = {}
for f in inv["files"]:
    if f["kind"] != "ckpt_kept" or f["plan"] not in plans:
        continue
    parts = f["arc"].split("/")
    runs.setdefault((f["plan"], f["job"], parts[-2]), []).append(f)
pick = []
for key, fs in sorted(runs.items(), key=lambda x: (x[0][0], x[0][1] or 0, x[0][2])):
    fs = sorted(fs, key=lambda f: f["arc"].split("/")[-1])
    if mode == "newest":
        pick.append(fs[-1])
    elif mode == "spaced":
        n = len(fs)
        idx = sorted({round(i * (n - 1) / (k - 1)) for i in range(k)}) if n > 1 and k > 1 else [n - 1]
        pick.extend(fs[i] for i in idx)
    elif mode == "after":
        done_stamps = [f["arc"].split("/")[-1] for f in fs if f["arc"] in seen]
        last = max(done_stamps) if done_stamps else ""
        pick.extend(f for f in fs if f["arc"].split("/")[-1] > last)
def h(f):
    f = dict(f); f["sha256"] = TA.sha256(TA.real(f["path"])); return f
with ThreadPoolExecutor(8) as ex:
    pick = list(ex.map(h, pick))
json.dump(dict(inv, files=pick, hashed=True), open(sys.argv[2], "w"), indent=1)
print(f"{mode}: {len(pick)} saves of {len(runs)} runs, {sum(f['bytes'] for f in pick)/1e9:.2f} GB")
