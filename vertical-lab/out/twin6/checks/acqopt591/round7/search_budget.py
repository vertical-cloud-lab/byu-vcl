"""Is gpbo7's search short of budget or of operators? (issue 591, round 7, step 4)

    cd vertical-lab
    python out/twin6/checks/acqopt591/round7/search_budget.py NPZ [NPZ ...] --out DIR

At each frozen decision point of ``gpbo7`` (its own MAP models refitted on the decision's rows, its acquisition), the
same search at two budgets: gpbo7's (population 64, 25 generations, one polish) and old ``gpbo_ga``'s (96, 60), for
gpbo7's GA (``acqopt.optimize``) and pymoo's ``MixedVariableGA`` followed by the same polish (``points.mvga``,
``acqopt.polish``). Three seeds each; every result made exact on the lab's grid and scored exactly (log acquisition).
Writes ``DIR/search_budget.json`` and ``.md``. Everything is simulated.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, ".")
import points as PT                         # noqa: E402

BUDGETS = {"gpbo7 (64 x 25)": (64, 25), "gpbo_ga (96 x 60)": (96, 60)}


def run(path, key="flaime_al", seeds=(0, 1, 2)):
    from twin import spaces as SP
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    dom = AO.Domain(SP.SPACES[key])
    if key == "flaime_al":
        bo7.add_cap(dom, bo7.mbs_row(dom), bo7.AL_MBS_MAX, "MBS")
    D = PT.load(path, key)
    fits = {}
    for k, (X, Y) in D["q"].items():
        f = bo7.Fit(k, "gp", n_min=2)
        f.update(X, Y)
        fits[k] = f
    made = bo7.MadeModel(list(range(dom.E + 3)))
    made.update(D["made"][0], D["made"][1])
    acq = bo7.Acq(key, {k: f.model for k, f in fits.items()}, D["base"], D["Xp"], made,
                  AO.CostModel(1000.0, np.zeros(dom.E)), dom, seed=0, mc=128)
    out = dict(npz=str(path), rows={k: len(v[1]) for k, v in D["q"].items()}, runs=[])
    for bname, (pop, gens) in BUDGETS.items():
        for s in seeds:
            t0 = time.perf_counter()
            r = AO.optimize(acq, dom, None, s, AO.GAConfig(pop=pop, gens=gens, n_seed=12, polish_top=1, polish_rand=0,
                                                           polish_iter=40))
            t1 = time.perf_counter() - t0
            _, v1 = PT.exact_value(acq, dom, r.get("z"))
            z2, _, t2 = PT.mvga(acq, dom, s, pop, gens)
            z2e, v2 = PT.exact_value(acq, dom, z2)
            v3, t3 = v2, 0.0
            if z2e is not None:
                t0 = time.perf_counter()
                zp, _, _ = AO.polish(acq, dom, z2e, np.random.default_rng([s, 591]), 0, 40)
                t3 = time.perf_counter() - t0
                if zp is not None:
                    v3 = max(v2, PT.exact_value(acq, dom, zp)[1])
            out["runs"].append(dict(budget=bname, seed=s, ga=v1, ga_s=round(t1, 1), mvga=v2, mvga_polish=v3,
                                    mvga_s=round(t2 + t3, 1)))
            print(path, out["runs"][-1], flush=True)
    return out


def report(res):
    L = ["| Point (rows) | Budget | gpbo7's GA + polish: per seed (mean s) | MixedVariableGA + polish: per seed (mean s) |",
         "|---|---|---|---|"]
    f = lambda v: "none" if v is None or not np.isfinite(v) else f"{v:.2f}"        # noqa: E731
    for r in res:
        tag = Path(r["npz"]).parent.name + "/" + Path(r["npz"]).stem + " (" + ", ".join(
            f"{k} {n}" for k, n in r["rows"].items()) + ")"
        for b in BUDGETS:
            rs = [x for x in r["runs"] if x["budget"] == b]
            L.append(f"| {tag} | {b} | " + ", ".join(f(x["ga"]) for x in rs) + f" ({np.mean([x['ga_s'] for x in rs]):.0f} s) | "
                     + ", ".join(f(x["mvga_polish"]) for x in rs) + f" ({np.mean([x['mvga_s'] for x in rs]):.0f} s) |")
    return "\n".join(L) + "\n"


def main(argv):
    outdir = Path(argv[argv.index("--out") + 1])
    outdir.mkdir(parents=True, exist_ok=True)
    res = [run(p) for p in argv if p.endswith(".npz")]
    (outdir / "search_budget.json").write_text(json.dumps(res, default=float, indent=1))
    (outdir / "search_budget.md").write_text(report(res))
    print(report(res))


if __name__ == "__main__":
    main(sys.argv[1:])
