"""Round 6f: the suggestion-time laws (twin/opt/think6.py ``LAWS``) fitted to the timing record.

    python out/twin6/checks/r6f/laws.py            # laws.json and laws.md beside this file; prints LAWS for think6.py

Reads ``out/twin6/saas/timings.jsonl`` and any shards not folded yet (``timings.d/``), keeps the rows made on the
reference machine (``think6.REF``: the EPYC 9V74 runner, one CPU), and fits each law by least squares on relative
error with non-negative coefficients (scipy's ``nnls`` on rows divided by the measured time):

* ``map_fit``: a MAP fit's evaluations (``evals``, the median over the full fits) times one evaluation's seconds
  (c0 + c2d x^2 d + c3 x^3, x = n / 1000), fitted to GP-BO's MAP fits (``bench_fit``, ``gp_map``, ``fit: map``, each
  with its ``evals``: in full up to n = 1,000, stopped after 12 evaluations past it);
* ``rebuild`` (c0 + c2d x^2 d + c3 x^3): ``gp_map`` rebuilds and each network node's (the ``net_*`` fit rows, per
  output: a node's seconds over its outputs);
* ``gpbo_acq``, ``saas_acq`` (c0 + c1 x + c2 x^2 + c3 x^3): the acquisitions;
* ``nuts_grad`` (c0 + c2 x^2 + c2d x^2 d + c3 x^3): ``bench_grad`` rows, one leapfrog step;
* ``nuts``: a chain is ``compile_s + leapfrog x (per_step_s + nuts_grad)``; ``leapfrog`` and ``per_step_s`` fitted
  to the full chains at BoTorch's defaults on the reference machine, ``compile_s`` their mean compile;
* ``net_acq`` per policy, campaign and kind of call (c0 + c1 x + c2 x^2 + c3 x^3, x the outputs' root mean square
  rows over 1,000): the ``net_*`` acquisition rows.

Everything is simulated.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import nnls

HERE = Path(__file__).resolve().parent
VL = HERE.parents[3]
REC = VL / "out" / "twin6" / "saas"
CPU = "9V74"


def rows():
    out = []
    files = [REC / "timings.jsonl"] + sorted((REC / "timings.d").glob("*.jsonl"))
    for f in files:
        if f.exists():
            out += [json.loads(l) for l in f.read_text().splitlines() if l.strip()]
    seen, keep = set(), []
    for r in out:
        if r["id"] in seen:
            continue
        seen.add(r["id"])
        if CPU in (r.get("hw") or {}).get("cpu", "") and r.get("event") in ("bench_fit", "bench_acq", "bench_grad"):
            keep.append(r)
    return keep


def _fit(X, t, names):
    X, t = np.asarray(X, float), np.asarray(t, float)
    w = 1.0 / np.maximum(t, 1e-6)
    c, _ = nnls(X * w[:, None], t * w)
    pred = X @ c
    err = pred / t - 1.0
    return {k: float(v) for k, v in zip(names, c)}, dict(n_rows=int(len(t)), max_rel_err=round(float(np.max(np.abs(err))), 3),
                                                          rms_rel_err=round(float(np.sqrt(np.mean(err ** 2))), 3))


def _feat(n, d, kind):
    x = n / 1000.0
    if kind == "kernel":           # c0, c2d, c3
        return [1.0, x * x * d, x ** 3]
    if kind == "grad":             # c0, c2, c2d, c3: a leapfrog step's kernel matrix (n^2 d), its solves and factor
        return [1.0, x * x, x * x * d, x ** 3]
    return [1.0, x, x * x, x ** 3]  # c0, c1, c2, c3


NAMES = {"kernel": ("c0", "c2d", "c3"), "grad": ("c0", "c2", "c2d", "c3"), "poly": ("c0", "c1", "c2", "c3")}


def fit_all(R):
    laws, qual, data = {}, {}, {}

    def put(name, pts, kind):
        if not pts:
            return
        X = [_feat(n, d, kind) for n, d, _ in pts]
        t = [s for _, _, s in pts]
        laws[name], qual[name] = _fit(X, t, NAMES[kind])
        data[name] = [dict(n=n, d=d, s=round(s, 4)) for n, d, s in pts]

    # a MAP fit is its evaluations (each a Cholesky factor and its backward pass) times an evaluation's seconds: the
    # law is fitted to the seconds an evaluation at each n and d (full fits and stopped ones), times the median
    # evaluations of the full fits (the optimizer's steps vary with the data, not with n in any law we could see)
    ev = [r for r in R if r["event"] == "bench_fit" and r.get("model") == "gp_map" and r.get("fit") == "map"
          and r.get("evals")]
    mp = [(r["n"], r["d"], r["wall_s"] / r["evals"]) for r in ev]
    rb = [(r["n"], r["d"], r["wall_s"]) for r in R if r["event"] == "bench_fit" and r.get("model") == "gp_map"
          and r.get("fit") == "rebuild"]
    for r in R:
        if r["event"] == "bench_fit" and str(r.get("model", "")).startswith("net_"):
            for k, v in (r.get("nodes") or {}).items():
                if v.get("n", 0) >= 3 and v.get("d") and v.get("outputs") and r.get("fit") != "map":
                    rb.append((v["n"], v["d"], v["wall_s"] / v["outputs"]))
    put("map_fit", mp, "kernel")
    full = [dict(campaign=r["campaign"], n=r["n"], d=r["d"], evals=r["evals"], wall_s=r["wall_s"]) for r in ev
            if r.get("full")]
    if full:
        laws["map_fit"]["evals"] = float(np.median([f["evals"] for f in full]))
        qual["map_fit"]["full_fits"] = full
    put("rebuild", rb, "kernel")
    put("gpbo_acq", [(r["n"], r["d"], r["wall_s"]) for r in R if r["event"] == "bench_acq"
                     and r.get("model") == "gp_map"], "poly")
    put("saas_acq", [(r["n"], r["d"], r["wall_s"]) for r in R if r["event"] == "bench_acq"
                     and r.get("model") == "saas_nuts"], "poly")
    put("nuts_grad", [(r["n"], r["d"], r["wall_s"]) for r in R if r["event"] == "bench_grad"], "grad")
    # the chain: wall = compile + L (o + grad(n, d)), over the full chains at BoTorch's defaults
    ch = [r for r in R if r["event"] == "bench_fit" and r.get("model", "saas_nuts") == "saas_nuts"
          and r.get("defaults") and "nuts" in r]
    if ch and "nuts_grad" in laws:
        g = laws["nuts_grad"]
        comp = float(np.mean([r["nuts"]["compile_s"] for r in ch]))
        A, b = [], []
        for r in ch:
            x = r["n"] / 1000
            gr = g["c0"] + g.get("c2", 0.0) * x * x + g["c2d"] * x * x * r["d"] + g["c3"] * x ** 3
            A.append([1.0, gr])                   # L o + L grad = wall - compile
            b.append(r["wall_s"] - r["nuts"]["compile_s"])
        A, b = np.asarray(A), np.asarray(b)
        w = 1.0 / np.maximum(b, 1e-3)
        c, _ = nnls(A * w[:, None], b * w)
        L = float(c[1])
        o = float(c[0] / L) if L > 0 else 0.0
        pred = A @ c
        laws["nuts"] = dict(compile_s=round(comp, 3), leapfrog=round(L, 1), per_step_s=round(o, 6))
        qual["nuts"] = dict(n_rows=len(ch), max_rel_err=round(float(np.max(np.abs(pred / b - 1))), 3),
                            chains=[dict(campaign=r["campaign"], n=r["n"], d=r["d"], wall_s=r["wall_s"],
                                         compile_s=r["nuts"]["compile_s"], leapfrog_samples=r["nuts"]["leapfrog"]["total"])
                                    for r in ch])
    na = {}
    for r in R:
        if r["event"] == "bench_acq" and str(r.get("model", "")).startswith("net_"):
            pol = r["model"][4:]
            what = (r.get("acq") or {}).get("what", "all")
            sizes = [v for v in ((r.get("acq") or {}).get("nodes") or {}).values() if v]
            nr = math.sqrt(sum(s * s for s in sizes) / len(sizes)) if sizes else 0.0
            na.setdefault(f"{pol}:{r['campaign']}:{what}", []).append((nr, 0, r["wall_s"]))
    laws["net_acq"], qual["net_acq"] = {}, {}
    for key, pts in sorted(na.items()):
        X = [_feat(n, 0, "poly") for n, _, _ in pts]
        laws["net_acq"][key], qual["net_acq"][key] = _fit(X, [s for _, _, s in pts], NAMES["poly"])
        data[f"net_acq:{key}"] = [dict(n_rms=round(n, 1), s=round(s, 4)) for n, _, s in pts]
    return laws, qual, data


def main():
    R = rows()
    laws, qual, data = fit_all(R)
    rnd = lambda d: {k: (rnd(v) if isinstance(v, dict) else float(f"{v:.6g}")) for k, v in d.items()}
    laws = rnd(laws)
    (HERE / "laws.json").write_text(json.dumps(dict(laws=laws, quality=qual, data=data, rows=len(R)), indent=1) + "\n")
    print("LAWS = " + json.dumps(laws, indent=1))
    print(json.dumps(qual, indent=1)[:3000])


if __name__ == "__main__":
    sys.exit(main())
