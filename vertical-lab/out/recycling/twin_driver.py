"""Issue 542: one twin run on round 6c's grid settings (generous stock, r6c and dec4 on), optionally with the revert
switch, summarized for the recycling sensitivity. Run from a twin tree's vertical-lab directory with TWIN_PIN=portable
and PYTHONHASHSEED=0 set."""
import argparse
import hashlib
import json
import lzma
import os
import sys
import time

sys.path.insert(0, os.getcwd())
import twin  # noqa: E402,F401  (applies the pin before numpy)
from twin import bench2 as B2  # noqa: E402
from twin import bench6 as B6  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--lab", default="vertical")
ap.add_argument("--policy", default="fast")
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--days", type=int, default=730)
ap.add_argument("--revert", default=None)
ap.add_argument("--out", required=True)
a = ap.parse_args()
plan = "parallel" if a.lab == "vertical" else "external"
opts = dict(r6c=True)
if a.revert:
    opts["revert"] = json.loads(a.revert) if a.revert.startswith("{") else a.revert
cfg = B6._cfg(a.lab, plan, a.policy, "generous", a.seed, days=a.days, **opts)
t0, c0 = time.time(), time.process_time()
out, tw = B6.simulate(cfg)
data = json.dumps(B6.event_log(tw, cfg)).encode()
sha = hashlib.sha256(data).hexdigest()
os.makedirs(a.out, exist_ok=True)
rid = B6.run_id(cfg)
open(os.path.join(a.out, rid + ".events.json.xz"), "wb").write(lzma.compress(data, preset=6))
row = json.loads(json.dumps(B2._jsonable(out)))
open(os.path.join(a.out, rid + ".row.json.xz"), "wb").write(lzma.compress(json.dumps(row).encode(), preset=6))
summ = dict(run_id=rid, cfg=cfg, events_sha256=sha, cpu_s=round(time.process_time() - c0, 1),
            wall_s=round(time.time() - t0, 1), campaigns={}, revert=row.get("revert"),
            readouts=row.get("readouts"), spend_totals=row["r6"]["spend"]["totals"], metal=row.get("metal"))
for k, c in row["campaigns"].items():
    summ["campaigns"][k] = {kk: c.get(kk) for kk in ("spent", "best_new", "n_new_alloys", "n_lots", "n_builds",
                                                     "n_designs", "spend_by", "per_alloy", "n_alloys_made")}
open(os.path.join(a.out, rid + ".summary.json"), "w").write(json.dumps(summ, indent=1))
print(rid, sha[:12], summ["cpu_s"], flush=True)
