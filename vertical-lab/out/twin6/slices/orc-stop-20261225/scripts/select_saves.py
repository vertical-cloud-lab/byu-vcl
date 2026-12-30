#!/usr/bin/env python3
"""ORC session 427-52681185319 (427-51741765495's select_saves.py, plus a list mode): pick kept saves from an
unhashed twin_archive.py inventory, hash them (8 threads), and write a hashed inventory for twin_archive.py pack.
  select_saves.py IN.json OUT.json newest PLAN..           each run's newest kept save
  select_saves.py IN.json OUT.json spaced K PLAN..         K saves a run, evenly spaced (newest and oldest included)
  select_saves.py IN.json OUT.json after MANIFEST.. -- PLAN..   each run's kept saves newer than any in the manifests
  select_saves.py IN.json OUT.json list FILE               the saves FILE lists, one "arc<TAB>sha256" a line
A run is (plan, job, run id); a kept save's arc is <plan>/job-<k>/checkpoints/<run>/<UTC stamp>.ckpt.xz.
In list mode every listed save must be in the inventory and its sha256 on ORC must equal the listed one (keep/index.tsv's,
from keepcheck.py); otherwise it exits 1 and writes nothing."""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path.home() / "vcl_hpc" / "orc-sif" / "hpc" / "byu_rc"))
import twin_archive as TA
inv = json.load(open(sys.argv[1])); mode = sys.argv[3]; rest = sys.argv[4:]
k = None; seen = set(); want = {}
if mode == "spaced":
    k = int(rest[0]); rest = rest[1:]
if mode == "after":
    i = rest.index("--"); mans, rest = rest[:i], rest[i + 1:]
    import csv
    for m in mans:
        for r in csv.DictReader(open(m)):
            seen.add(r["file"])
if mode == "list":
    for ln in open(rest[0]):
        if ln.strip():
            a, h = ln.rstrip("\n").split("\t")[:2]
            want[a] = h
    rest = []
plans = set(rest)
runs = {}
for f in inv["files"]:
    if f["kind"] != "ckpt_kept" or (mode != "list" and f["plan"] not in plans):
        continue
    parts = f["arc"].split("/")
    runs.setdefault((f["plan"], f["job"], parts[-2]), []).append(f)
pick = []
if mode == "list":
    got = {}
    for fs in runs.values():
        for f in fs:
            if f["arc"] in want and f["arc"] not in got:
                got[f["arc"]] = f
    missing = sorted(set(want) - set(got))
    if missing:
        print(f"list: {len(missing)} listed saves not in the inventory, e.g. {missing[:3]}"); sys.exit(1)
    pick = [got[a] for a in sorted(got)]
for key, fs in sorted(runs.items(), key=lambda x: (x[0][0], x[0][1] or 0, x[0][2])):
    if mode == "list":
        break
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
if mode == "list":
    bad = [f["arc"] for f in pick if f["sha256"] != want[f["arc"]]]
    if bad:
        print(f"list: {len(bad)} saves whose sha256 on ORC differs from keep/index.tsv's, e.g. {bad[:3]}"); sys.exit(1)
json.dump(dict(inv, files=pick, hashed=True), open(sys.argv[2], "w"), indent=1)
print(f"{mode}: {len(pick)} saves of {len(runs)} runs, {sum(f['bytes'] for f in pick)/1e9:.2f} GB"
      + (", every sha256 equal to keep/index.tsv's" if mode == "list" else ""))
