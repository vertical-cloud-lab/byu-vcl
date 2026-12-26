"""PR 606, step 2: the full model's calibration at designs nobody chose (companion of ``why606.py``).

    cd vertical-lab
    python out/twin6/checks/pilot606/why/why606_rand.py RUN DAY[,DAY..] [N]

At a frozen decision (``why606.frozen``'s rebuild, the same fitted models), ``N`` designs drawn uniformly from the
search's own region (``Domain.sample_uniform``, on the lab's grid), each with the full model's prediction
(``why606.model_at``) and the truth's 8 parts (``why606.truth_at``). The same z scores and P(feasible) against realized
as at the picks, so that the error at the picks can be told apart from the model's error on new designs at large: if
the model is calibrated (or evenly overconfident) at random designs and optimistic at the picks, the acquisition is
choosing the designs it is most wrong about (the optimizer's curse). Writes ``rand_RUN_dDAY.json``. Everything is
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


def main(run, days, n):
    W._setup()
    import ablate as AB
    from frozen import _domain
    from twin import oracle
    rp = W.run_paths(run)
    dom = _domain(W.KEY)
    camp = oracle._camp(W.KEY, seed=rp["seed"])
    recs = W.decisions(run)
    for day in days:
        t0 = time.process_time()
        r = next(x for x in recs if x["day"] >= day - 1e-9)
        P = W.snapshot(run, r["idx"])
        models, made, score, _ = AB.fit_models(P, dom)
        full = AB.build("full", P, dom, models, made, score)
        Z = dom.sample_uniform(n, np.random.default_rng([606, int(day)]))
        out = []
        for z in Z:
            zg = dom.to_grid(z)
            zg = zg if zg is not None else z
            m = W.model_at(full, zg)
            t = W.truth_at(camp, dom, zg)
            out.append(dict(model=m, z_scores=W.zscores(m, t), true={k: t[k] for k in t if k != "y_parts"}))
        (HERE / f"rand_{run}_d{int(day)}.json").write_text(json.dumps(dict(run=run, day=r["day"], n=n, designs=out),
                                                                     default=float))
        print(run, r["day"], n, "designs", round(time.process_time() - t0, 1), "cpu s", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], [float(x) for x in a[1].split(",")], int(a[2]) if len(a) > 2 else 200)
