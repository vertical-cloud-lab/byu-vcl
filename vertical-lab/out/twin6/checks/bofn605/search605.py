"""Issue 605, item 5 (issue 593's item 1 for ``bofn7``): how close ``acqopt.optimize`` gets to the best of
``bofn7``'s own acquisition, with times, at frozen points of the paired runs.

    cd vertical-lab
    python out/twin6/checks/bofn605/search605.py FREEZE_DIR --out DIR [--only NAME,...] [--seeds 2] [--ref-seeds 1]

At each dump (``TWIN605_FREEZE``), the network is fitted on the dump's rows (``frozen605.fit_net``) and ``bofn7``'s
first-pick acquisition is built as the planner builds it (``bofn7.NetAcq``: qLogNEI through the network with
``gpbo7``'s objective and constraints, the dump's baseline and designs in flight, the "made" classifier on the dump's
lots, the dump's cost line). ``acqopt.optimize`` then maximizes it with the dump's seeds and taboo set at three budgets:

* round 7's search, which the paired runs used (``e218c76``: GA 64 x 25, then a 40-step gradient polish of the best);
* round 8's search, which the merged code uses (GA 64 x 50, no polish);
* a reference 8 times round 8's evaluations (GA 128 x 200, then a 150-step polish of the best six and three others).

Each with ``--seeds`` search seeds (the reference with ``--ref-seeds``). Reported: the best log acquisition found, the gap to the best any search found at
that point, the evaluations and the CPU seconds. Writes ``DIR/search605.json`` and ``DIR/search605.md``. Everything is
simulated.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import frozen605 as F  # noqa: E402

from twin.opt import acqopt as AO  # noqa: E402
from twin.opt import bo7 as B7  # noqa: E402
from twin.opt import bofn7 as BF  # noqa: E402

BUDGETS = {
    "round 7 (paired runs)": dict(pop=64, gens=25, n_seed=12, polish_top=1, polish_rand=0, polish_iter=40),
    "round 8 (merged code)": dict(pop=64, gens=50, n_seed=12, polish_top=0, polish_rand=0, polish_iter=0),
    "reference (8x)": dict(pop=128, gens=200, n_seed=12, polish_top=6, polish_rand=3, polish_iter=150),
}


def point(rec, n_seeds, ref_seeds=1):
    pol = F.planner(rec)
    dom = pol.dom
    _fits, net = F.fit_net(rec, pol)
    c = rec["cost"]
    cost = AO.CostModel(c["c0"], np.array(c["s"]), c.get("err", 0.0))
    made = B7.MadeModel(list(range(dom.E + 3)), seed=int(rec["seed"]))
    made.update(np.array(rec["D"]["made"][0]), np.array(rec["D"]["made"][1]))
    ref = (rec["D"].get("cu_ref") or (None, 9.0))[1]
    obj, cons = pol.objective(ref)
    acq = BF.NetAcq(net, rec["D"]["base"], np.asarray(rec["Xp"]).reshape(-1, dom.d), made, cost, dom, obj, cons,
                    seed=int(rec["seed"]) * 7 + int(rec["day"]), mc=pol.MC)
    taboo = [(np.asarray(rec["U_made"]).reshape(-1, dom.E), pol.D_TAKEN), (np.zeros((0, dom.E)), pol.D_BATCH)]
    seedZ = np.asarray(rec["seedZ"]).reshape(-1, dom.d)
    out = dict(campaign=rec["campaign"], seed=rec["seed"], day=rec["day"], n_base=int(len(rec["D"]["base"])),
               n_base_kept=acq.n_base_kept, n_pend=acq.n_pend, runs={})
    for name, ga in BUDGETS.items():
        cfg = AO.GAConfig(**ga)
        for s in range(ref_seeds if name.startswith("reference") else n_seeds):
            n0, t0 = acq.n_eval, time.process_time()
            res = AO.optimize(acq, dom, seedZ, seed=1000 + s, cfg=cfg, taboo=taboo)
            cpu = time.process_time() - t0
            val = float(res.get("value", res.get("f", float("nan")))) if res.get("z") is not None else None
            if val is None or not np.isfinite(val):
                val = float(acq(np.asarray(res["z"])[None])[0]) if res.get("z") is not None else None
            out["runs"].setdefault(name, []).append(dict(seed=s, value=val, evals=int(acq.n_eval - n0),
                                                         cpu_s=round(cpu, 2)))
            print(rec["campaign"], rec["seed"], round(rec["day"]), name, s, val, round(cpu, 1), flush=True)
    best = max(r["value"] for rs in out["runs"].values() for r in rs if r["value"] is not None)
    out["best"] = best
    for rs in out["runs"].values():
        for r in rs:
            r["gap"] = None if r["value"] is None else best - r["value"]
    return out


def report(results):
    L = ["Best log acquisition found by each search at each frozen point (mean over search seeds), its gap to the best "
         "any search found there, evaluations and CPU seconds a search:", "",
         "| Point | Baseline kept / tested | " + " | ".join(f"{n}: gap, evals, CPU s" for n in BUDGETS) + " |",
         "|---|---|" + "---|" * len(BUDGETS)]
    for r in results:
        cells = []
        for n in BUDGETS:
            rs = r["runs"].get(n) or []
            ok = [x for x in rs if x["gap"] is not None]
            cells.append("–" if not ok else f"{np.mean([x['gap'] for x in ok]):.3f} (max {max(x['gap'] for x in ok):.3f}), "
                         f"{np.mean([x['evals'] for x in ok]):.0f}, {np.mean([x['cpu_s'] for x in ok]):.1f}")
        L.append(f"| {r['campaign']} s{r['seed']} d{r['day']:.0f} | {r['n_base_kept']} / {r['n_base']} | " + " | ".join(cells) + " |")
    return "\n".join(L) + "\n"


def main(argv):
    d = Path(argv[0])
    outdir = Path(argv[argv.index("--out") + 1]) if "--out" in argv else d
    only = argv[argv.index("--only") + 1].split(",") if "--only" in argv else None
    n_seeds = int(argv[argv.index("--seeds") + 1]) if "--seeds" in argv else 2
    ref_seeds = int(argv[argv.index("--ref-seeds") + 1]) if "--ref-seeds" in argv else 1
    outdir.mkdir(parents=True, exist_ok=True)
    prev = json.loads((outdir / "search605.json").read_text()) if (outdir / "search605.json").exists() else []
    seen = {(r["campaign"], r["seed"], round(r["day"])) for r in prev}
    results = list(prev)
    for p in sorted(d.glob("*.pkl.xz")):
        if only and not any(o in p.name for o in only):
            continue
        rec = F.load(p)
        if (rec["campaign"], rec["seed"], round(rec["day"])) in seen:
            continue
        results.append(point(rec, n_seeds, ref_seeds))
        (outdir / "search605.json").write_text(json.dumps(results, indent=1, default=float))
        (outdir / "search605.md").write_text(report(results))
    print(report(results))


if __name__ == "__main__":
    main(sys.argv[1:])
