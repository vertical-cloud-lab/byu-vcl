"""Item 7's cost cut, tried at frozen points: a search's second and third picks warm-started from the previous pick's
last population, with fewer generations (issue 591, round 8). Everything is simulated.

    cd vertical-lab
    python out/twin6/checks/acqopt591/round8/warm8.py DAY [DAY ...] --seeds 0-7 --out DIR

``gpbo7`` takes 3 picks a search, each from its own GA (64 x 50, no polish) on the acquisition with the earlier picks
in ``X_pending``. A pick's acquisition differs from the one before it by one pending design, so its GA could start
from the last population instead of from scratch. At each frozen point (``search/frozen.py``: round 7's paired run,
aluminum, seed 0) and search seed, both ways take the same first pick; then

* **cold** (``gpbo7`` now): picks 2 and 3 each from a fresh GA of 64 x 50;
* **warm G** (G = 25, 15): picks 2 and 3 each from a GA of 64 x G whose first population is the best 60 of the
  previous pick's last one and 4 new uniform draws.

Each pick is scored exactly on its own acquisition (the pending designs and earlier picks as ``gpbo7`` has them), and
its true utility is the twin's truth for seed 0 at its own settings (``search8.true_u``). The models are fitted once a
point, as ``gpbo7`` fits once a search. Writes ``DIR/warm8.json`` and ``DIR/warm8.md``.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "search"))
sys.path.insert(0, str(HERE.parents[4]))

D_BATCH = 0.08                 # gpbo_ga._Opt's distance between a batch's picks (composition features)
COLD = dict(pop=64, gens=50, n_seed=12, polish_top=0, polish_rand=0, polish_iter=40, keep_log=False)


def _pick(acq, dom, AO, seed, cfg, picked, seeds=None):
    """``acqopt.optimize``'s choice from one GA (no polish): the best design that meets every limit and keeps its
    distance from the earlier picks; also the GA's last population, best first."""
    taboo = [(dom.comp_u(np.array(picked)) if picked else np.zeros((0, dom.E)), D_BATCH)]
    t0 = time.process_time()
    ga = AO.run_ga(acq, dom, seeds, seed, AO.GAConfig(**cfg), taboo=taboo)
    t = time.process_time() - t0
    ok = np.array([not dom.check_exact(x) for x in ga["X"]]) & np.isfinite(ga["F"])
    ok &= ~np.any(dom.taboo_g(ga["X"], taboo) > 0, axis=1)
    order = np.argsort(-ga["F"])
    pop = ga["X"][order]
    if not ok.any():
        return None, t, pop
    i = [j for j in order if ok[j]][0]
    return ga["X"][i].copy(), t, pop


def run_point(day, seeds, out):
    import frozen
    import search8 as S8
    from twin import oracle
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    P = frozen.frozen_point(S8.TRACE, S8.KEY, day)
    dom = frozen._domain(S8.KEY)
    t0 = time.process_time()
    fits = {}
    for k, (X, Y) in P["q"].items():
        f = bo7.Fit(k, "gp", n_min=2)
        f.update(X, Y)
        fits[k] = f
    made = bo7.MadeModel(list(range(dom.E + 3)))
    made.update(P["made"][0], P["made"][1])
    t_fit = time.process_time() - t0
    models = {k: f.model for k, f in fits.items()}
    camp = oracle._camp(S8.KEY, seed=0)
    cost = AO.CostModel(1000.0, np.zeros(dom.E))

    def acq_with(picked, s):
        Xp = np.asarray(P["Xp"], float).reshape(-1, dom.d)
        if picked:
            Xp = np.vstack([Xp, dom.to_unit(np.array(picked))])
        return bo7.Acq(S8.KEY, models, P["base"], Xp, made, cost, dom, seed=s, mc=128)

    rec = dict(day=day, fit_cpu_s=round(t_fit, 2), rows={k: len(v[0]) for k, v in P["q"].items()}, runs=[])
    for s in seeds:
        rng = np.random.default_rng([s, 8])
        aseeds = [int(rng.integers(1 << 30)) for _ in range(3)]
        gseeds = [int(rng.integers(1 << 30)) for _ in range(3)]
        a0 = acq_with([], aseeds[0])
        z1, t1, pop1 = _pick(a0, dom, AO, gseeds[0], COLD, [])
        if z1 is None:
            continue
        for mode, gens in (("cold", 50), ("warm25", 25), ("warm15", 15)):
            picked, pop, tt, vals, trues = [z1], pop1, [t1], [float(a0(z1[None])[0])], [S8.true_u(camp, dom, z1)]
            for i in (1, 2):
                a = acq_with(picked, aseeds[i])
                if mode == "cold":
                    z, t, pop = _pick(a, dom, AO, gseeds[i], COLD, picked)
                else:
                    cfg = dict(COLD, gens=gens, n_seed=60)       # the last population's best 60, and 4 new draws
                    z, t, pop = _pick(a, dom, AO, gseeds[i], cfg, picked, seeds=pop[:60])
                tt.append(t)
                if z is None:
                    vals.append(None)
                    trues.append(None)
                    break
                vals.append(float(a(z[None])[0]))
                trues.append(S8.true_u(camp, dom, z))
                picked.append(z)
            r = dict(seed=s, mode=mode, cpu_s=[round(x, 2) for x in tt], value=vals,
                     true=[(x or {}).get("mean") if isinstance(x, dict) else x for x in trues],
                     picks=[p.tolist() for p in picked])
            rec["runs"].append(r)
            print(f"d{day} s{s} {mode}: cpu {sum(tt):.1f} s values {['%.3f' % v if v is not None else None for v in vals]} "
                  f"true {r['true']}", flush=True)
            (out / f"warm_d{int(day)}.json").write_text(json.dumps(rec, indent=1, default=float))
    return rec


def report(out):
    L = ["# Warm-started picks at frozen points (issue 591, round 8, item 7)", "",
         "Picks 2 and 3 of a search, each scored on its own acquisition. CPU s: the two picks' GAs together "
         "(pick 1 is the same in every mode). Simulated.", "",
         "| Day | Mode | Seeds | CPU s, picks 2-3 | Pick 2: log acq. mean (vs cold) | Pick 3: log acq. mean (vs cold) "
         "| True utility, picks 2-3 mean | Same pick 2 as cold |", "|---|---|---|---|---|---|---|---|"]
    res = []
    for f in sorted(out.glob("warm_d*.json")):
        rec = json.loads(f.read_text())
        res.append(rec)
        R = rec["runs"]
        cold = {r["seed"]: r for r in R if r["mode"] == "cold"}
        for mode in ("cold", "warm25", "warm15"):
            rs = [r for r in R if r["mode"] == mode and len(r["value"]) == 3 and None not in r["value"]]
            if not rs:
                continue
            cpu = np.mean([sum(r["cpu_s"][1:]) for r in rs])
            v2 = np.mean([r["value"][1] for r in rs])
            v3 = np.mean([r["value"][2] for r in rs])
            d2 = np.mean([r["value"][1] - cold[r["seed"]]["value"][1] for r in rs if r["seed"] in cold])
            d3 = np.mean([r["value"][2] - cold[r["seed"]]["value"][2] for r in rs if r["seed"] in cold])
            tu = np.mean([np.mean([t or 0.0 for t in r["true"][1:]]) for r in rs])
            same = sum(1 for r in rs if r["seed"] in cold and np.allclose(r["picks"][1], cold[r["seed"]]["picks"][1]))
            L.append(f"| {rec['day']:g} | {mode} | {len(rs)} | {cpu:.1f} | {v2:.3f} ({d2:+.3f}) | {v3:.3f} ({d3:+.3f}) | "
                     f"{tu:.3f} | {same} |")
    (out / "warm8.json").write_text(json.dumps(res, indent=1, default=float))
    (out / "warm8.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def main(argv):
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else HERE / "warm"
    out.mkdir(parents=True, exist_ok=True)
    if argv[0] == "report":
        return report(out)
    spec = argv[argv.index("--seeds") + 1] if "--seeds" in argv else "0-7"
    a, b = (spec.split("-") + [spec])[:2]
    seeds = list(range(int(a), int(b) + 1))
    days = [float(x) for x in argv if not x.startswith("--") and x.replace(".", "").isdigit() and x != spec]
    for day in days:
        run_point(day, seeds, out)
    report(out)


if __name__ == "__main__":
    import torch
    torch.set_num_threads(1)
    main(sys.argv[1:])
