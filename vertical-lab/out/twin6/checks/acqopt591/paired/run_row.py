"""One row of a paired campaign (issue 591): ``bench6.simulate`` for one planner, round 6c, generous stock, pickled.

    cd vertical-lab
    TWIN_ACQOPT_LOG=/tmp/logs python out/twin6/checks/acqopt591/paired/run_row.py LAB POLICY SEED DAYS OUT.pkl.xz [--r6g]

LAB is ``conventional`` (external supply) or ``vertical`` (parallel). ``--r6g`` is round 6g's lab, the one the network
arms run in. The rows of this directory were made this way on a GitHub-hosted AMD EPYC 7763 shared by up to twelve
processes. Everything is simulated.
"""
import json
import lzma
import os
import pickle
import sys
import time

a = [x for x in sys.argv[1:] if not x.startswith("--")]
lab, policy, seed, days, out_path = a[0], a[1], int(a[2]), int(a[3]), a[4]
os.environ["TWIN6_DAYS"] = str(days)                    # read when bench6 is imported
import torch                                            # noqa: E402

torch.set_num_threads(1)
sys.path.insert(0, ".")
from twin import bench6 as B6                          # noqa: E402

cfg = B6._cfg(lab, "parallel" if lab == "vertical" else "external", policy, "generous", seed, r6c=True,
              **({"r6g": True} if "--r6g" in sys.argv else {}))
t0 = time.time()
out, tw = B6.simulate(cfg)
print(B6.run_id(cfg), round(time.time() - t0, 1), "s", flush=True)
for k, c in out["campaigns"].items():
    print(k, "best_new", c["best_new"], "tested", c["n_new_alloys"], "counts", json.dumps(c["policy_counts"]), flush=True)
with lzma.open(out_path, "wb") as fh:
    pickle.dump(out, fh)
