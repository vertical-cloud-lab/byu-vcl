"""PR 606, step 2: does gpbo7's search ride on its own fixed QMC samples? (companion of ``why606.py``)

    cd vertical-lab
    python out/twin6/checks/pilot606/why/why606_mc.py r7 DAY[,DAY..]          # round 8's own points (round 7's run)
    python out/twin6/checks/pilot606/why/why606_mc.py RUN DAY[,DAY..]         # a frozen point of round 8's runs

gpbo7's acquisition is a Monte Carlo estimate on one fixed set of 128 QMC draws (``bo7.Acq``: seed 0), and the GA
maximizes that estimate over the whole region. Where most of a design's value comes from a few joint draws (a design
the models give a small chance of meeting both bars and a large utility if it does), the search can find designs that
are worth much less on any other set of draws. At a frozen point (rows and models rebuilt exactly, as
``why606_r7.py`` / ``why606.py frozen``), the full acquisition is built again with QMC seeds 1-4 at 128 draws and seed 0
at 1024, and every pick already made there (every variant, every search seed) is valued under each. Writes
``mc_RUN_dDAY.json``. Everything is simulated.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import why606 as W          # noqa: E402

CONFIGS = ((0, 128), (1, 128), (2, 128), (3, 128), (4, 128), (0, 1024))


def main(run, days):
    W._setup()
    import ablate as AB
    import frozen
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    dom = frozen._domain(W.KEY)
    for day in days:
        c0 = time.process_time()
        if run == "r7":
            P = frozen.frozen_point(AB.TRACE, W.KEY, day)
            src = json.loads((HERE / f"r7_d{int(day)}.json").read_text())
            picks = src["round8_picks"] + [x for x in src["runs"] if x["variant"] != "full"]   # full s0: round 8's own pick
        else:
            recs = W.decisions(run)
            r = next(x for x in recs if x["day"] >= day - 1e-9)
            P = W.snapshot(run, r["idx"])
            src = json.loads((HERE / f"frozen_{run}_d{int(day)}.json").read_text())
            picks = src["runs"]
        picks = [x for x in picks if x.get("z") is not None]
        models, made, score, _ = AB.fit_models(P, dom)
        Z = np.array([x["z"] for x in picks], float)
        vals = {}
        for seed, mc in CONFIGS:
            acq = bo7.Acq(W.KEY, models, P["base"], P["Xp"], made, AO.CostModel(1000.0, np.zeros(dom.E)), dom,
                          seed=seed, mc=mc)
            vals[f"s{seed}_mc{mc}"] = acq(Z, chunk=8).tolist()
        out = dict(run=run, day=day, configs=[f"s{s}_mc{m}" for s, m in CONFIGS],
                   picks=[dict(variant=x["variant"], seed=x["seed"], true=x["true"]["mean"], why=x["true"]["why"],
                               p_dens=x["model"]["p_dens"], p_crack=x["model"]["p_crack"],
                               value={k: v[i] for k, v in vals.items()}) for i, x in enumerate(picks)],
                   cpu_s=round(time.process_time() - c0, 1))
        (HERE / f"mc_{run}_d{int(day)}.json").write_text(json.dumps(out, default=float))
        print(f"{run} d{day:g}: {len(picks)} picks, {out['cpu_s']} cpu s", flush=True)
        for v in sorted({x["variant"] for x in out["picks"]}):
            ps = [x for x in out["picks"] if x["variant"] == v]
            a = np.mean([x["value"]["s0_mc128"] for x in ps])
            b = np.mean([np.mean([x["value"][f"s{s}_mc128"] for s in (1, 2, 3, 4)]) for x in ps])
            c = np.mean([x["value"]["s0_mc1024"] for x in ps])
            print(f"   {v:16s} n {len(ps)} feasible {sum(x['true'] > 0 for x in ps)}  log acq: seed 0 {a:.2f}, "
                  f"seeds 1-4 {b:.2f}, 1024 draws {c:.2f}", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], [float(x) for x in a[1].split(",")])
