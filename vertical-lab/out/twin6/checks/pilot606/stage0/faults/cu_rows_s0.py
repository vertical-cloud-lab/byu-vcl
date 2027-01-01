"""Fault 3 (PR 606, 2026-12-31): for each saved ``bofn7`` checkpoint, how many rows copper's network nodes have, and
how many of aluminum's ``ys`` rows have the crack parent exactly at the floor, log(0.01). Reads the planner's own
fits; the truth is not read. Everything is simulated.

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/faults/cu_rows_s0.py OUT.json CKPT [CKPT ...]
"""
import json
import sys
import warnings

sys.path.insert(0, ".")
warnings.simplefilter("ignore")
import torch  # noqa: E402

from twin import ckpt6  # noqa: E402

res = {}
for path in sys.argv[2:]:
    st = ckpt6.load(path)
    p = st["tw"].campaigns["onr_cu"].policy; p = getattr(p, "inner", p)
    nf = getattr(p, "nfits", None) or {}
    rows = {k: (0 if f.X is None else int(f.X.shape[0])) for k, f in nf.items()}
    pa = getattr(st["tw"].campaigns["flaime_al"].policy, "inner", st["tw"].campaigns["flaime_al"].policy)
    ys = pa.nfits["ys"].X
    floor = None if ys is None else int((torch.as_tensor(ys)[:, -1] - (-4.605170185988091)).abs().lt(1e-9).sum())
    res[path.split("/")[-1]] = dict(cu_rows=rows, al_ys_rows=None if ys is None else int(ys.shape[0]), al_ys_at_floor=floor)
    print(path.split("/")[-1], "cu max rows", max(rows.values()) if rows else None, "al ys rows", res[path.split("/")[-1]]["al_ys_rows"], "at floor", floor, flush=True)
json.dump(res, open(sys.argv[1], "w"), indent=1)
