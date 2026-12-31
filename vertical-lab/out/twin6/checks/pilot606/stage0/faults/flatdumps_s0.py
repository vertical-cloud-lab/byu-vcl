"""Fault 3 (PR 606, 2026-12-31): the stage-0 ``bofn7`` runs whose checkpoints were not kept, checked from their
per-decision dumps instead (``logs_NAME/CAMPAIGN_*/dNNNNN.npz``: each network node's training rows at that decision,
``NODE_X``). Rows are only appended between decisions and the models refit inside a decision, so if every decision
is dumped, a node refit on a parent column that was the same on every row exactly when some dump shows that node
with 2 or more rows (a model is fitted from 2) and a constant parent column. ``fault3/nodes.json`` gives each node's
unit columns and parents (read from a checkpoint). Prints, per run and campaign, the dumps against the decisions the
run's memory log counts, and any flat parent column. The truth is not read. Everything is simulated.

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/faults/flatdumps_s0.py OUT.json RUN_DIR [RUN_DIR ...]   # the artifacts' stage0-NAME/
"""
import json
import sys
from pathlib import Path

import numpy as np

NODES = json.loads((Path(__file__).resolve().parent / "fault3" / "nodes.json").read_text())
MIN_RANGE = 1e-6
out = {}
for d in map(Path, sys.argv[2:]):
    name = d.name.replace("stage0-", "")
    mem = d / f"{name}.mem.jsonl"
    counts = {}
    if mem.exists():
        lines = [json.loads(x) for x in mem.read_text().splitlines() if x.strip()]
        counts = lines[-1].get("counts") or {} if lines else {}
    rec = {}
    for sub in sorted((d / f"logs_{name}").glob("*")):
        camp = "flaime_al" if sub.name.startswith("flaime_al") else "onr_cu" if sub.name.startswith("onr_cu") else None
        if camp is None:
            continue
        dumps = sorted(sub.glob("d*.npz"))
        flat = []
        for f in dumps:
            z = np.load(f, allow_pickle=False)
            for node, spec in NODES[camp].items():
                k = f"{node}_X"
                if k not in z.files or not spec["parents"]:
                    continue
                X = z[k]
                if X.shape[0] < 2 or X.shape[1] != spec["n_unit"] + len(spec["parents"]):
                    continue
                P = X[:, spec["n_unit"]:]
                w = P.max(0) - P.min(0)
                cols = [spec["parents"][j] for j in range(P.shape[1]) if w[j] < MIN_RANGE]
                if cols:
                    flat.append([f.stem, node, int(X.shape[0]), cols])
        dec = (counts.get(camp) or {}).get("decisions")
        rec[camp] = dict(dumps=len(dumps), decisions=dec, flat=flat)
    out[name] = rec
    print(name, {c: (r["dumps"], r["decisions"], r["flat"][:3]) for c, r in rec.items()}, flush=True)
Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
