"""PR 606 stage 0 (plan606.md section 4): what share of each seed's truly best designs the CALPHAD screen passes, with
the screen right, as the pilot runs it, and wrong.

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/arms/screen_s0.py [N=5000] [seeds=0-7]   # -> screen_s0.json, screen_s0.md

For each truth seed and campaign: ``N`` designs drawn uniformly from the planners' own search space (``acqopt.Domain``,
every composition limit and every atomizer and print or deposit setting; ``Domain.sample_uniform``, as the oracle's
random stage draws them), each scored by its true utility at its own settings (``oracle606.u_design``, one atomizer
draw: the draws move a design's utility by about 1e-5). The truly top-decile designs are the best tenth of the sample
of the designs with a positive true utility (most random designs score 0: cracked, porous or out of specification, so a
tenth of the whole sample would be mostly ties at 0), at least 10 of them. The table also gives every positive design
(the feasible ones).
For each screen (``arms_s0.screened``: ``right`` the truth's own gate quantities, ``pilot`` the pilot's open node,
``wrong`` the truth's crack-gate quantities reflected about the gate) the share of those designs the node's gates pass
(``policies.Tiered.passes``: aluminum's 1.3 x Kou's index < 250 and liquidus < 900 degC; copper's liquidus <= 1,250
degC, freezing range < 110 K and beta at 900 degC < 0.3), the share of the whole sample passed, and the best true
utility among the passed designs as a share of the sample's best (the MS&T level's "the best design the screen passes
reaches 63.5 % of the optimum"). Aluminum's funnel also applies FLAIME's mineral gates, which are not the node's; the
table gives the node's gates alone and, for aluminum, with the mineral gates as ``tiered`` applies them.

The truth is read here only to score and to make the ``right`` and ``wrong`` screens. Everything is simulated.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json                 # noqa: E402
import math                 # noqa: E402
import sys                  # noqa: E402
import time                 # noqa: E402
from pathlib import Path    # noqa: E402

import numpy as np          # noqa: E402

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[5]                                   # vertical-lab
sys.path.insert(0, str(LAB))
sys.path.insert(0, str(LAB / "out" / "twin6" / "checks" / "pilot606" / "oracle"))
KEYS = ("flaime_al", "onr_cu")
SCREENS = ("right", "pilot", "wrong")
GATE_Q = {"flaime_al": ("kou_K", "liquidus_C"), "onr_cu": ("liquidus_C", "freezing_range_K", "beta_900")}
ARRAYS = {}                  # (seed, key) -> the sample's true utilities and gate quantities (``arrays=PATH``: saved)


def node_pass(key: str, out: dict) -> bool:
    if key == "flaime_al":
        return 1.3 * out["kou_K"] < 250 and out["liquidus_C"] < 900
    return out["liquidus_C"] <= 1250 and out["freezing_range_K"] < 110 and out["beta_900"] < 0.3


def mineral_pass(comp: dict) -> bool:
    from twin import policies as P1
    from twin import usgs
    b = usgs.mineral_burden(comp)
    return not (b["mbs_lin"] > 0.174 or b["cmdri_log"] > 1.5 * P1._ref_cmdri())


def one(seed: int, key: str, n: int) -> dict:
    from twin import spaces as SP
    from twin.opt import acqopt as AO
    from twin.opt import arms_s0
    import oracle606
    t0, c0 = time.time(), time.process_time()
    camp = oracle606.camp_of(key, seed)
    sp = SP.SPACES[key]
    dom = AO.Domain(sp)
    rng = np.random.default_rng([int(seed), 606, 7, KEYS.index(key)])
    Z = dom.sample_uniform(n, rng)
    designs = [dom.to_design(z) for z in Z]
    u = np.array([oracle606.u_design(camp, d, k=1) for d in designs])
    comps = [sp.composition(d) for d in designs]
    outs = {s: [arms_s0.screened(key, seed, c, s) for c in comps] for s in SCREENS}
    pas = {s: np.array([node_pass(key, o) for o in outs[s]]) for s in SCREENS}
    ARRAYS[(seed, key)] = dict(u=u, **{f"{s}_{q}": np.array([o[q] for o in outs[s]], float) for s in ("pilot", "right")
                                       for q in GATE_Q[key]})
    if key == "flaime_al":
        mpass = np.array([mineral_pass(c) for c in comps])
        pas.update({f"{s}+mineral": pas[s] & mpass for s in SCREENS})
        ARRAYS[(seed, key)]["mineral"] = mpass
    pos = np.flatnonzero(u > 0)
    n_top = max(10, int(np.ceil(0.1 * len(pos))))
    top = pos[np.argsort(-u[pos])][:n_top] if len(pos) else np.zeros(0, int)
    best = float(u.max()) if len(u) else 0.0
    res = dict(seed=int(seed), key=key, n=int(n), positive=int(len(pos)), n_top=int(len(top)),
               u_best=round(best, 5), u_top_min=round(float(u[top].min()), 5) if len(top) else None,
               screens={})
    for s, p in pas.items():
        res["screens"][s] = dict(
            top_share=round(float(p[top].mean()), 4) if len(top) else None,
            positive_share=round(float(p[pos].mean()), 4) if len(pos) else None,
            all_share=round(float(p.mean()), 4),
            best_passed_share=round(float(u[p].max() / best), 4) if (p.any() and best > 0) else 0.0)
    res["cpu_s"] = round(time.process_time() - c0, 1)
    res["wall_s"] = round(time.time() - t0, 1)
    return res


def table(rows) -> str:
    out = ["| campaign | seed | sample | positive | top decile | top decile passed: right | pilot | wrong | "
           "positive passed: right | pilot | wrong | whole sample passed: right | pilot | wrong | "
           "best passed / best: pilot |", "|" + "---|" * 15]

    def pc(x):
        return "-" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.0%}"

    def row(lab, seed, r, top, pos, alls, best, extra=""):
        return (f"| {lab} | {seed} | {extra} | " + " | ".join(pc(x) for x in top) + " | " +
                " | ".join(pc(x) for x in pos) + " | " + " | ".join(pc(x) for x in alls) + f" | {pc(best)} |")
    for r in rows:
        s = r["screens"]
        out.append(row(r["key"], r["seed"], r, [s[c]["top_share"] for c in SCREENS],
                       [s[c]["positive_share"] for c in SCREENS], [s[c]["all_share"] for c in SCREENS],
                       s["pilot"]["best_passed_share"],
                       f"{r['n']} | {r['positive']} | {r['n_top']} (u >= {r['u_top_min']})")
                   .replace(f"| {r['n']} | {r['positive']} |", f"| {r['n']} | {r['positive']} |", 1))
    for key in KEYS:
        rr = [r for r in rows if r["key"] == key]
        if not rr:
            continue
        m = lambda f, c: float(np.mean([r["screens"][c][f] for r in rr if r["screens"][c][f] is not None]  # noqa: E731
                                       or [np.nan]))
        out.append(row(f"**{key}, mean**", f"{len(rr)} seeds", None, [m("top_share", c) for c in SCREENS],
                       [m("positive_share", c) for c in SCREENS], [m("all_share", c) for c in SCREENS],
                       m("best_passed_share", "pilot"), " | | "))
    if any(r["key"] == "flaime_al" for r in rows):
        out += ["", "Aluminum with FLAIME's mineral gates as well (the funnel's full screen; the gates are not the "
                "node's):", "", "| seed | top decile passed: right | pilot | wrong |", "|---|---|---|---|"]
        for r in rows:
            if r["key"] == "flaime_al":
                out.append(f"| {r['seed']} | " + " | ".join(pc(r['screens'][c + '+mineral']['top_share'])
                                                         for c in SCREENS) + " |")
    return "\n".join(out)


def main(argv):
    kv = dict(a.split("=", 1) for a in argv if "=" in a)
    n = int(kv.get("N", 5000))
    a, _, b = kv.get("seeds", "0-7").partition("-")
    seeds = range(int(a), int(b or a) + 1)
    from twin import bench6 as B6        # noqa: F401  (the engine's imports, as the runs have them)
    from twin.opt import arms_s0
    arms_s0.set_screen("pilot")
    rows = []
    out = HERE / kv.get("out", "screen_s0")
    for seed in seeds:
        for key in KEYS:
            r = one(seed, key, n)
            rows.append(r)
            print(json.dumps(r), flush=True)
            out.with_suffix(".json").write_text(json.dumps(dict(n=n, rows=rows), indent=1))
    if kv.get("arrays"):
        np.savez_compressed(kv["arrays"], **{f"s{sd}_{k}_{q}": v for (sd, k), a in ARRAYS.items()
                                             for q, v in a.items()})
    out.with_suffix(".md").write_text(table(rows) + "\n")
    print(table(rows))


if __name__ == "__main__":
    main(sys.argv[1:])
