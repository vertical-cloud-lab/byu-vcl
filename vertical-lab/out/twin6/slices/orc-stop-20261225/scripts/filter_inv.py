#!/usr/bin/env python3
"""An inventory (twin_archive.py inventory, unhashed) narrowed to one copy group and hashed:
  filter_inv.py IN.json OUT.json g1            everything but the saves (rows, events, errors, logs, records)
  filter_inv.py IN.json OUT.json saves PLAN..  the kept and live saves of these plans
sha256 of each file kept, in parallel threads; hashed=True so twin_archive.py pack takes it."""
import hashlib, json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path.home() / "vcl_hpc" / "orc-sif" / "hpc" / "byu_rc"))
import twin_archive as TA
inv = json.load(open(sys.argv[1]))
mode = sys.argv[3]
SAVES = ("ckpt_kept", "ckpt_live", "ckpt_tmp")
if mode == "g1":
    files = [f for f in inv["files"] if f["kind"] not in SAVES]
else:
    plans = set(sys.argv[4:])
    files = [f for f in inv["files"] if f["kind"] in ("ckpt_kept", "ckpt_live") and f["plan"] in plans]
def h(f):
    f = dict(f); f["sha256"] = TA.sha256(TA.real(f["path"])); return f
with ThreadPoolExecutor(8) as ex:
    files = list(ex.map(h, files))
inv = dict(inv, files=files, hashed=True)
json.dump(inv, open(sys.argv[2], "w"), indent=1)
kinds = {}
for f in files:
    k = kinds.setdefault(f["kind"], [0, 0]); k[0] += 1; k[1] += f["bytes"]
print(f"{mode}: {len(files)} files, {sum(f['bytes'] for f in files)/1e9:.3f} GB;", {k: (v[0], round(v[1]/1e6, 1)) for k, v in sorted(kinds.items())})
