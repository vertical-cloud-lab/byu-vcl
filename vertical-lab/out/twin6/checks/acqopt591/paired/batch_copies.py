"""Issue 591: how alike a decision's picks are to the GP, and what the engine says about the designs behind them.

For every decision a planner logged (``TWIN_ACQOPT_LOG``'s ``decisions.jsonl``), the largest kernel correlation between
two of its picks, under the GP's own RBF kernel and fitted lengthscales: 1 means the GP can't tell the two apart, 0
that they are independent. With few results the lengthscales are long and every pair looks alike to the GP, so the
smallest plain distance between two picks in the GP's inputs is reported too (0.08 is the distance rule's floor in
composition alone). For the old planners, the same from the saved decision points (``snaps/``: their three picks
and their posterior). Also, per run, the designs in flight and failed at the last decision (``work_state``), and the
share of picks the gradient polish improved.

    python out/twin6/checks/acqopt591/paired/batch_copies.py LOGDIR [LOGDIR ...] [--snaps SNAP_GLOB]

Everything is simulated.
"""
from __future__ import annotations

import glob
import json
import lzma
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))


def dmin(A):
    """The smallest distance between two picks in the GP's inputs (``Space.encode``: amounts over their bounds, settings
    on their unit range)."""
    A = np.asarray(A, float)
    return min(float(np.linalg.norm(A[i] - A[j])) for i in range(len(A)) for j in range(i + 1, len(A)))


def kmax(A, ls):
    A = np.asarray(A, float)
    ls = np.asarray(ls, float)
    ls = ls[0] if ls.ndim == 2 else ls
    return max(float(np.exp(-0.5 * np.sum(((A[i] - A[j]) / ls) ** 2))) for i in range(len(A))
               for j in range(i + 1, len(A)))


def from_logs(logdir):
    """The new planners' decisions; their picks are logged as designs in their own units (``z``)."""
    from twin.opt import acqopt as AO
    from twin.spaces import SPACES
    logdir = Path(logdir)
    f = logdir / "decisions.jsonl"
    R = [json.loads(line) for line in (open(f) if f.exists() else lzma.open(f.with_suffix(".jsonl.xz"), "rt"))]
    if not R:
        return None
    sp = SPACES[R[0]["campaign"]]
    dom = AO.Domain(sp)
    mc, dm = [], []
    for r in R:
        if len(r["picks"]) >= 2:
            A = dom.features(np.array([p["z"] for p in r["picks"]], float))
            mc.append(kmax(A, r["hyper"]["ls"]))
            dm.append(dmin(A))
    src = [p["source"] for r in R for p in r["picks"]]
    last = R[-1]
    return dict(run=logdir.parent.parent.name + "/" + logdir.name, decisions=len(R), days=[R[0]["day"], last["day"]],
                max_corr_median=float(np.median(mc)) if mc else None,
                share_over_0_9=float(np.mean(np.array(mc) > 0.9)) if mc else None,
                share_over_0_99=float(np.mean(np.array(mc) > 0.99)) if mc else None,
                min_dist_median=float(np.median(dm)) if dm else None,
                share_closer_than_0_15=float(np.mean(np.array(dm) < 0.15)) if dm else None,
                polished=src.count("ga+polish"), ga_only=src.count("ga"),
                last=dict(day=last["day"], results=last.get("n_obs"), failed=last.get("n_failed"),
                          in_flight=last.get("n_inflight"), old_private_list=last.get("n_inflight_private")))


def from_snaps(pattern):
    from twin.opt import acqopt as AO
    from twin.spaces import SPACES
    mc, dm = [], []
    for f in sorted(glob.glob(pattern)):
        with lzma.open(f, "rb") as fh:
            S = pickle.load(fh)
        if S["node_kind"] == "gp" and len(S["picks"]) >= 2 and S["n"] >= 4:
            dom = AO.Domain(SPACES[S["key"]])
            A = dom.features(np.asarray(S["picks"], float))      # the saved picks are designs in their own units
            mc.append(kmax(A, S["post"]["ls"]))
            dm.append(dmin(A))
    return dict(run="old planner: " + pattern.split("/")[-1], decisions=len(mc),
                max_corr_median=float(np.median(mc)) if mc else None,
                share_over_0_9=float(np.mean(np.array(mc) > 0.9)) if mc else None,
                share_over_0_99=float(np.mean(np.array(mc) > 0.99)) if mc else None,
                min_dist_median=float(np.median(dm)) if dm else None,
                share_closer_than_0_15=float(np.mean(np.array(dm) < 0.15)) if dm else None)


if __name__ == "__main__":
    a = sys.argv[1:]
    out = []
    if "--snaps" in a:
        i = a.index("--snaps")
        out.append(from_snaps(a[i + 1]))
        a = a[:i] + a[i + 2:]
    for d in a:
        r = from_logs(d)
        if r:
            out.append(r)
    print(json.dumps(out, indent=1))
