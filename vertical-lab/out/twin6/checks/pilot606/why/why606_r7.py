"""PR 606, step 2: round 8's own three ablation points, where gpbo7's full acquisition picked 5 of 24 feasible designs
(companion of ``why606.py``).

    cd vertical-lab
    python out/twin6/checks/pilot606/why/why606_r7.py [SEEDS] [DAYS]

Round 8's ablation (``acqopt591/round8/ablate``) froze ROUND 7's paired gpbo7 run (automated lab, seed 0: ``ablate.TRACE``)
at days 214.292, 270.458 and 330, rebuilding the rows from its trace (``frozen.frozen_point``), not round 8's own runs.
At each of those points, with the rows and models rebuilt exactly as there (``ablate.fit_models``, ``ablate.build``):

- qLogNEI's incumbent (``why606.incumbent``) over every tested design, and separately over the tested designs under and
  above the mineral-burden cap (``bo7.Acq``'s objective has no cap, so a tested design above it that the models think
  meets both bars counts at its uncapped utility in the baseline, though the planner and the truth score it 0);
- every pick in round 8's point file (8 seeds x 6 variants) scored again by the full model (``why606.model_at``) and the
  truth's 8 parts (``why606.truth_at``), with the z scores of ``why606.zscores``;
- gpbo7's own search again at the first seed (a check that the rebuild is round 8's) and the counterfactual
  ``full_capped`` (tested designs above the cap left out of the baseline, as ``why606_cap.py``) at SEEDS (default 0-3).

Writes ``r7_dDAY.json``. Everything is simulated.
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

DAYS = (214.2917, 270.4583, 330.0)


def _post_ufeas(full, X, mc=512):
    """Posterior mean of u x 1{both constraints} at each row of X (the joint posterior, as ``why606.incumbent``)."""
    import torch
    from botorch.sampling import SobolQMCNormalSampler
    if not len(X):
        return np.zeros(0)
    Xt = torch.as_tensor(np.asarray(X, float), dtype=torch.double)
    with torch.no_grad():
        S = SobolQMCNormalSampler(sample_shape=torch.Size([mc]), seed=1)(full.model.posterior(Xt))
        u = full.objective_fn(S, Xt)
        feas = torch.ones_like(u)
        for c in full.cons:
            feas = feas * (c(S) <= 0).to(u)
        return (u * feas).mean(0).numpy()


def main(seeds, days):
    env = W._setup()
    import ablate as AB
    import frozen
    import search8 as S8
    from twin import oracle
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    dom = frozen._domain(W.KEY)
    camp = oracle._camp(W.KEY, seed=0)
    cfg = AO.GAConfig(**W.GA)
    row = bo7.mbs_row(dom)
    for day in days:
        c0 = time.process_time()
        P = frozen.frozen_point(AB.TRACE, W.KEY, day)
        models, made, score, _ = AB.fit_models(P, dom)
        full = AB.build("full", P, dom, models, made, score)
        full(dom.sample_uniform(64, np.random.default_rng(0)))
        w = np.array([dom.from_unit(x[None])[0][:dom.E] for x in P["base"]])
        mbs = w @ row
        keep = mbs <= bo7.AL_MBS_MAX + 1e-12
        pm = _post_ufeas(full, P["base"])
        out = dict(day=day, env=env, trace="/".join(Path(AB.TRACE).parts[-6:]), n_base=int(len(P["base"])),
                   pending=int(len(P["Xp"])), n_base_kept=full.n_base_kept, n_pend_kept=full.n_pend,
                   best_obs=float(np.max(P["obs"])), n_above_cap=int((~keep).sum()),
                   incumbent=W.incumbent(full, P),
                   incumbent_under_cap=W.incumbent(full, dict(P, base=P["base"][keep], obs=P["obs"][keep])),
                   above_cap=[dict(mbs=float(mbs[i]), obs=float(P["obs"][i]), post_mean_ufeas=float(pm[i]),
                                   design=S8.describe(full, dom, dom.from_unit(np.asarray(P["base"][i])[None])[0]))
                              for i in np.flatnonzero(~keep)],
                   max_post_mean_under=float(pm[keep].max()) if keep.any() else None,
                   max_post_mean_above=float(pm[~keep].max()) if (~keep).any() else None)
        print(f"d{day:g}: {out['n_base']} tested ({out['n_above_cap']} above the cap), best observed "
              f"{out['best_obs']:.3f}, E[max] {out['incumbent']['tested']['e_max']:.3f} (under the cap "
              f"{out['incumbent_under_cap']['tested']['e_max']:.3f}), max posterior mean under / above the cap "
              f"{out['max_post_mean_under']} / {out['max_post_mean_above']}", flush=True)
        # round 8's picks, scored again
        pf = json.loads((W.R8 / "ablate" / f"point_d{int(day)}.json").read_text())
        resc = []
        for x in pf["runs"]:
            if x.get("z") is None:
                continue
            z = np.asarray(x["z"], float)
            m = W.model_at(full, z)
            t = W.truth_at(camp, dom, z)
            tr8 = x["true"]["mean"] if isinstance(x.get("true"), dict) else x.get("true")
            resc.append(dict(variant=x["variant"], seed=x["seed"], z=x["z"], design=x["design"], value_full=x["value_full"],
                             model=m, z_scores=W.zscores(m, t), true={k: t[k] for k in t if k != "y_parts"},
                             true_parts=t["y_parts"], true_r8=tr8))
        out["round8_picks"] = resc
        dev = max(abs(r["true"]["mean"] - r["true_r8"]) for r in resc if r["true_r8"] is not None)
        print(f"d{day:g}: {len(resc)} of round 8's picks scored again (truth differs from round 8's by at most "
              f"{dev:.2e})", flush=True)
        # the searches: full (check) and full_capped
        Pc = dict(P, base=P["base"][keep], obs=P["obs"][keep])
        cap = AB.build("full", Pc, dom, models, made, score) if (~keep).any() else None
        if cap is not None:
            cap(dom.sample_uniform(64, np.random.default_rng(0)))
        colds = AB.colds_at(day)
        runs = []
        for name, acq, ss in (("full", full, seeds[:1]), ("full_capped", cap, seeds if cap is not None else [])):
            for s in ss:
                s0 = time.process_time()
                res = AO.optimize(acq, dom, None, s, cfg)
                zg, v_own = S8.exact_value(acq, dom, res.get("z"))
                if zg is None:
                    runs.append(dict(variant=name, seed=s, z=None))
                    continue
                m = W.model_at(full, zg)
                t = W.truth_at(camp, dom, zg)
                same = [r for r in pf["runs"] if r["variant"] == name and r["seed"] == s and r.get("z") is not None]
                runs.append(dict(variant=name, seed=s, value_own=v_own, value_full=float(full(zg[None])[0]),
                                 cpu_s=round(time.process_time() - s0, 3), design=S8.describe(full, dom, zg),
                                 z=zg.tolist(), model=m, z_scores=W.zscores(m, t),
                                 true={k: t[k] for k in t if k != "y_parts"}, true_parts=t["y_parts"],
                                 made=AB.made_truth(camp, dom, zg, colds),
                                 same_as_round8=bool(np.allclose(same[0]["z"], zg)) if same else None))
                print(f"d{day:g} {name} s{s} true {t['mean']:.3f} ({t['why']}) P(dens) {m['p_dens']:.2f} "
                      f"P(crack) {m['p_crack']:.2f} full {runs[-1]['value_full']:.2f}"
                      + (f" same as round 8: {runs[-1]['same_as_round8']}" if name == "full" else ""), flush=True)
        out["runs"] = runs
        out["cpu_s"] = round(time.process_time() - c0, 1)
        (HERE / f"r7_d{int(day)}.json").write_text(json.dumps(out, default=float))
        print(f"d{day:g} done, {out['cpu_s']} cpu s", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    main([int(x) for x in a[0].split(",")] if a else [0, 1, 2, 3],
         [float(x) for x in a[1].split(",")] if len(a) > 1 else list(DAYS))
