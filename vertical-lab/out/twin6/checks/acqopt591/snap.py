"""Issue 591: saved decision points. Runs an old planner (``gpbo`` or ``saasbo``, round 6c's engine, exactly as the
grid runs it) and saves every ``every``-th fresh decision: the fitted posterior (``acqopt.Post``, the node's own
numbers), the designs in flight, the data, the cost model, the 384 designs of ``pool`` it scored, its three picks, and
the base designs ``pool``'s local moves start from (so a list of any size can be remade offline). Nothing here draws
from the planner's random generators or changes what it does: a run with snapshots is the run without them.

    python out/twin6/checks/acqopt591/snap.py LAB POLICY SEED DAYS [EVERY] [OUT_DIR]

Everything is simulated.
"""
from __future__ import annotations

import lzma
import os
import pickle
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VL = HERE.parents[3]
sys.path.insert(0, str(VL))

from twin import bench6 as B6                     # noqa: E402
from twin.opt import acqopt as AO                 # noqa: E402


def hook(pol, out: Path, lab: str, seed: int, every: int):
    dom = AO.Domain(pol.space)
    orig_propose, orig_pool = pol.propose, pol.pool
    st = dict(i=0, pool=None, saved=0)
    rng = np.random.default_rng([seed, 5910])          # the cost model's check only, never the planner's

    def pool(v, *a, **k):
        c = orig_pool(v, *a, **k)
        st["pool"] = c
        return c

    def propose(v, n):
        s0 = getattr(pol, "_cache_state", None)
        st["pool"] = None
        xp_before = np.array(list(pol.inflight_x.values())) if getattr(pol, "inflight_x", None) else None
        t0 = time.perf_counter()
        acts = orig_propose(v, n)
        dt = time.perf_counter() - t0
        s1 = getattr(pol, "_cache_state", None)
        if s1 is None or s1 == s0 or st["pool"] is None:
            return acts
        st["i"] += 1
        if (st["i"] - 1) % every:
            return acts
        obs = pol.observed(v)
        X = np.array([pol.space.encode(v["design_inputs"][d]) for d, _ in obs])
        y = np.array([u for _, u in obs])
        top = sorted(obs, key=lambda r: -r[1])[:6]
        top = [(d, u) for d, u in top] + [(d, 0.0) for d in pol.sound_parents(v) if d not in {o[0] for o in top}]
        bases = [dict(v["design_inputs"][d]) for d, _ in top]
        ranked = [d for d, _ in sorted(obs, key=lambda r: -r[1])[:8]]
        ranked += [d for d in pol.sound_parents(v) if d not in ranked]
        seedZ = np.array([dom.from_design(v["design_inputs"][d]) for d in ranked]) if ranked else np.zeros((0, dom.d))
        post = AO.Post.from_node(pol.node)
        cost = AO.CostModel.from_view(pol, v, dom, rng, n_check=16)
        old_cost = np.array([pol.cost_new(v, d) for d in st["pool"]])
        picks = [a["design"] for a in (pol._cache or [])]
        snap = dict(key=pol.key, policy=pol.name, lab=lab, seed=seed, idx=st["i"] - 1, day=v["now_h"] / 24.0,
                    n=len(y), X=X, y=y, Xp=xp_before if xp_before is not None else np.zeros((0, dom.d)),
                    post=post.state(), node_kind=getattr(pol.node, "kind", "gp"), cost=cost.state(),
                    pool=np.array([dom.from_design(d) for d in st["pool"]]), pool_cost=old_cost,
                    picks=np.array([dom.from_design(d) for d in picks]),
                    picks_acq=[a.get("_acq") for a in (pol._cache or [])], bases=bases, seedZ=seedZ,
                    old_wall_s=dt, proc0=dict(pol.proc0))
        with lzma.open(out / f"{pol.key}_{lab}_{pol.name}_s{seed}_d{st['i'] - 1:04d}.pkl.xz", "wb") as fh:
            pickle.dump(snap, fh)
        st["saved"] += 1
        return acts

    pol.propose, pol.pool = propose, pool
    return st


def main(argv):
    lab, policy, seed, days = argv[0], argv[1], int(argv[2]), int(argv[3])
    every = int(argv[4]) if len(argv) > 4 else 3
    out = Path(argv[5]) if len(argv) > 5 else Path(os.environ.get("ACQ591_SNAPS", "/tmp/acq/snaps"))
    out.mkdir(parents=True, exist_ok=True)
    os.environ["TWIN6_DAYS"] = str(days)
    plan = "parallel" if lab == "vertical" else "external"
    cfg = B6._cfg(lab, plan, policy, "generous", seed, r6c=True)
    orig = B6.make_policies
    stats = {}

    def mk(name, s):
        pols = orig(name, s)
        for k, p in pols.items():
            stats[k] = hook(p, out, lab, seed, every)
        return pols
    B6.make_policies = mk
    t0 = time.time()
    res, tw = B6.simulate(cfg)
    print(B6.run_id(cfg), round(time.time() - t0, 1), "s", {k: (v["i"], v["saved"]) for k, v in stats.items()},
          {k: (c["best_new"], c["n_new_alloys"]) for k, c in res["campaigns"].items()}, flush=True)
    with lzma.open(out / f"row_{B6.run_id(cfg)}_d{days}.pkl.xz", "wb") as fh:
        pickle.dump(res, fh)


if __name__ == "__main__":
    main(sys.argv[1:])
