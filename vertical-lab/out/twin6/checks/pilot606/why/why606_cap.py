"""PR 606, step 2: the counterfactual for the phantom incumbent (companion of ``why606.py``).

    cd vertical-lab
    python out/twin6/checks/pilot606/why/why606_cap.py RUN DAY[,DAY..] [SEEDS]

At a frozen decision (``why606.frozen``'s rebuild, the same fitted models), gpbo7's full acquisition with the tested
designs above the mineral-burden cap left out of qLogNEI's baseline (``full_capped``): the same as giving the objective
the planner's own cap (``al_obs_utility`` scores them 0), since every candidate already meets the cap. Searched and
scored as in ``why606.py``; the picks go into ``frozen_RUN_dDAY.json`` as variant ``full_capped``. Everything is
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
import why606 as W          # noqa: E402


def main(run, days, seeds):
    W._setup()
    import ablate as AB
    import search8 as S8
    from frozen import _domain
    from twin import oracle
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    rp = W.run_paths(run)
    dom = _domain(W.KEY)
    camp = oracle._camp(W.KEY, seed=rp["seed"])
    recs = W.decisions(run)
    cfg = AO.GAConfig(**W.GA)
    row = bo7.mbs_row(dom)
    for day in days:
        r = next(x for x in recs if x["day"] >= day - 1e-9)
        f = HERE / f"frozen_{run}_d{int(day)}.json"
        out = json.loads(f.read_text())
        P = W.snapshot(run, r["idx"])
        models, made, score, _ = AB.fit_models(P, dom)
        full = AB.build("full", P, dom, models, made, score)
        w = np.array([dom.from_unit(x[None])[0][:dom.E] for x in P["base"]])
        keep = (w @ row) <= bo7.AL_MBS_MAX + 1e-12
        Pc = dict(P, base=P["base"][keep], obs=P["obs"][keep])
        cap = AB.build("full", Pc, dom, models, made, score)
        cap(dom.sample_uniform(64, np.random.default_rng(0)))
        out.setdefault("variants", {})["full_capped"] = dict(n_base_kept=cap.n_base_kept, n_pend_kept=cap.n_pend,
                                                             n_base_dropped=int((~keep).sum()))
        out["runs"] = [x for x in out["runs"] if not (x["variant"] == "full_capped" and x["seed"] in seeds)]
        colds = AB.colds_at(r["day"], trace=rp["trace"])
        for s in seeds:
            c0 = time.process_time()
            res = AO.optimize(cap, dom, None, s, cfg)
            cpu = time.process_time() - c0
            zg, v_own = S8.exact_value(cap, dom, res.get("z"))
            if zg is None:
                out["runs"].append(dict(variant="full_capped", seed=s, z=None))
                continue
            m = W.model_at(full, zg)
            t = W.truth_at(camp, dom, zg)
            out["runs"].append(dict(variant="full_capped", seed=s, value_own=v_own, value_full=float(full(zg[None])[0]),
                                    cpu_s=round(cpu, 3), design=S8.describe(full, dom, zg), z=zg.tolist(), model=m,
                                    z_scores=W.zscores(m, t), true={k: t[k] for k in t if k != "y_parts"},
                                    true_parts=t["y_parts"], made=AB.made_truth(camp, dom, zg, colds)))
            print(f"{run} d{r['day']:g} full_capped s{s} (dropped {int((~keep).sum())}) true {t['mean']:.3f} "
                  f"({t['why']}) P(dens) {m['p_dens']:.2f} P(crack) {m['p_crack']:.2f}", flush=True)
        f.write_text(json.dumps(out, default=float))


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], [float(x) for x in a[1].split(",")], [int(x) for x in a[2].split(",")] if len(a) > 2 else [0, 1, 2, 3])
