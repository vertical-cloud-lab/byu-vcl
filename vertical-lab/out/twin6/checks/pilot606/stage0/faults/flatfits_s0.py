"""Fault 3 (PR 606, 2026-12-31): which ``bofn7`` runs refitted a network node while one of its parent columns was the
same on every row, so that ``NodeFit._bounds`` (before ``FLAT_AS_IS``) gave that column a range of 2e-7. Each node's
log lists its refits by row count; a refit on k rows saw the node's first k rows, since rows are only ever appended
between refits (``bo7.Fit.update`` refits when they are not). Reads saved checkpoints; the truth is not read.
Everything is simulated.

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/faults/flatfits_s0.py OUT.json CKPT [CKPT ...]
"""
import json
import sys
import warnings
from pathlib import Path

sys.path.insert(0, ".")
warnings.simplefilter("ignore")
import torch  # noqa: E402

from twin import ckpt6  # noqa: E402

MIN_RANGE = 1e-6
out = {}
for path in sys.argv[2:]:
    st = ckpt6.load(path)
    rec = {}
    for camp, c in st["tw"].campaigns.items():
        p = getattr(c.policy, "inner", c.policy)
        parents = {nd.name: tuple(getattr(nd, "parents", ())) for nd in getattr(p, "nodes", [])}
        for name, f in (getattr(p, "nfits", None) or {}).items():
            if f.X is None:
                continue
            X = torch.as_tensor(f.X, dtype=torch.double)
            nu = f.n_unit
            if X.shape[1] <= nu:
                continue
            fits = [int(k) for k, what, _ in f.log if what == "fit"]
            flat = []
            for k in fits:
                P = X[:k, nu:]
                w = P.max(0).values - P.min(0).values
                cols = [parents[name][j] for j in range(P.shape[1]) if w[j] < MIN_RANGE]
                if cols:
                    flat.append([k, cols, [round(float(P[0, j]), 6) for j in range(P.shape[1]) if w[j] < MIN_RANGE]])
            last = [k for k in fits][-1] if fits else None
            rec[f"{camp}:{name}"] = dict(rows=int(len(X)), refits=len(fits), flat_refits=flat,
                                         flat_now=bool(flat and flat[-1][0] == last))
    key = Path(path).name
    hit = {k: v["flat_refits"] for k, v in rec.items() if v["flat_refits"]}
    out[key] = dict(nodes=rec, flat=hit)
    print(key, hit if hit else "-", flush=True)
Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
