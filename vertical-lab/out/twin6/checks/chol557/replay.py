#!/usr/bin/env python3
"""Issue 557: replay one run on the fixed engine (bench6's cfg for its run id), optionally from a checkpoint or to a
stop day, and look at every matrix that np.linalg.cholesky refuses on the way.

It wraps ``tinygp.safe_factor``. When the matrix built from ``_k``'s expanded distances fails (where round 6g's engine
raised), it saves the draw's inputs (``retryN.npz``) and diagnostics (``retryN.json``: the smallest eigenvalue of both
forms, the shortest lengthscales and their columns, the output scale and noise), prints them, and lets the fixed code
carry on. At the end it prints the row's ``chol_retries``.

JAX's NUTS draws are reproducible only within a CPU family, so a seed reaches ORC's crash state only on the CPU ORC ran
it on (Zen 3 for ``saas_orc``); on this runner's Intel CPU seed 10 parted from ORC after 67 chains (README, section 6).
Run from vertical-lab/ with TWIN_PIN=portable PYTHONHASHSEED=0 PYTHONPATH=$PWD, for example
``python out/twin6/checks/chol557/replay.py r6c_vertical_parallel_saasbo_generous_s10 --out /tmp/replay_s10``."""
import argparse, json, os, sys, time, traceback
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("rid")
ap.add_argument("--out", required=True)
ap.add_argument("--ckpt", default=None, help="checkpoint path: loaded if it exists, saved at --stop-day")
ap.add_argument("--stop-day", type=float, default=None)
ap.add_argument("--max-retries", type=int, default=0, help="stop the run after this many retries (0: never)")
a = ap.parse_args()

out = Path(a.out)
out.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("TWIN6_OUT", str(out / "twin6"))
os.environ.setdefault("TWIN_SAAS_OUT", str(out / "saas"))
os.environ.setdefault("JAX_PLATFORMS", "cpu")

import twin                                  # the pin, before numpy and torch load
import numpy as np
from twin import bench6 as B6
from twin import repro as R
from twin.opt import saas6, tinygp as TG

print("pin", R.STATE.get("pin"), "hash", os.environ.get("PYTHONHASHSEED"), "engine", TG.__file__, flush=True)
assert hasattr(TG, "safe_factor"), "not the new engine"
name, cfg = B6.by_id()[a.rid]
print("cfg", json.dumps(cfg), flush=True)
ST = {"k": 0}
_safe_factor = TG.safe_factor


def mineig(M):
    try:
        return float(np.linalg.eigvalsh(M).min())
    except Exception as e:
        return repr(e)


def safe_factor(K, rebuild, node, extra="", **info):
    try:
        np.linalg.cholesky(K)
        return _safe_factor(K, rebuild, node, extra, **info)
    except np.linalg.LinAlgError:
        pass
    k = ST["k"]
    ST["k"] += 1
    fr = sys._getframe(1)
    me, s = fr.f_locals.get("self"), fr.f_locals.get("s")
    t0 = time.time()
    Kd = rebuild()
    meta = dict(k=k, where=type(me).__name__, extra=extra, info=info, n=int(len(K)),
                sim_day=None if node is None or getattr(node, "sim_h", None) is None else node.sim_h / 24.0,
                node_n=None if node is None else int(node.n), ctx=None if node is None else getattr(node, "ctx", None),
                mean_diag=float(np.mean(np.diag(K))), mineig_expanded=mineig(K), mineig_direct=mineig(Kd),
                max_abs_diff=float(np.max(np.abs(K - Kd))))
    try:
        np.linalg.cholesky(Kd)
        meta["direct_factors"] = True
    except np.linalg.LinAlgError:
        meta["direct_factors"] = False
    if isinstance(me, saas6.TinySAAS) and s is not None:
        X = np.asarray(me.X)
        ls = np.asarray(me.ls[s], float)
        order = np.argsort(ls)[:5]
        nvals = [int(len(np.unique(X[:, j]))) for j in order]
        meta.update(draw=int(s), draws=int(len(me.os)), outputscale=float(me.os[s]), noise=float(me.noise[s]),
                    ls_shortest=[float(ls[j]) for j in order], ls_cols=[int(j) for j in order],
                    distinct_values_in_col=nvals, col_value=[float(X[0, j]) for j in order],
                    ls_median=float(np.median(ls)),
                    other_draws_min_ls=[float(np.min(me.ls[t])) for t in range(len(me.os))])
        np.savez(out / f"retry{k}.npz", X=X, ls=np.asarray(me.ls), os=np.asarray(me.os), noise=np.asarray(me.noise), draw=s)
    meta["diag_seconds"] = round(time.time() - t0, 2)
    (out / f"retry{k}.json").write_text(json.dumps(meta, indent=1, default=str))
    print("RETRY", json.dumps(meta, default=str), flush=True)
    res = _safe_factor(K, rebuild, node, extra, **info)
    print("RECORDED", json.dumps(res[1], default=str), flush=True)
    if a.max_retries and ST["k"] >= a.max_retries:
        raise SystemExit(f"stopping after {ST['k']} retries, as asked")
    return res


TG.safe_factor = safe_factor
t0 = time.time()
try:
    res, info = B6.simulate(cfg, ckpt=a.ckpt, stop_day=a.stop_day)
    if res is None:
        print("SAVED", json.dumps(info, default=str), flush=True)
    else:
        print("FINISHED", res["days_run"], {k: c["best_new"] for k, c in res["campaigns"].items()}, flush=True)
        rt = {k: c.get("chol_retries") for k, c in (res.get("r6", {}).get("r6c", {}).get("r6f", {}).get("campaigns") or {}).items()}
        print("ROW chol_retries", json.dumps(rt, default=str), flush=True)
        import lzma
        with lzma.open(out / f"{a.rid}.row.json.xz", "wt") as fh:
            json.dump(res, fh, default=str)
except SystemExit as e:
    print("STOPPED", e, "after", round(time.time() - t0), "s", flush=True)
    sys.exit(0)
except Exception:
    print("RAISED after", round(time.time() - t0), "s", flush=True)
    traceback.print_exc()
    sys.exit(3)
print("wall", round(time.time() - t0), "s", flush=True)
