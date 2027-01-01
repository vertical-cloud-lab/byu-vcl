"""Fault 2 (PR 606, 2026-12-31): ``random_filtered``'s filter on saved states, with the pilot's noise handling and the
new, and with and without aluminum's mineral-burden cap in its region. A diagnostic, not a run.

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/faults/filter_s0.py DL_DIR OUT.json

Loads the kept checkpoints of stage 0's ``conventional_random_filtered`` runs (seeds 0-1, days 120 and 240, both
noise versions: ``DL_DIR/<run id>/stage0-<run>/<run>.dDAY.ckpt.xz``), takes each run's own planner and its view at that
moment, and draws ``CALLS`` calls of ``N_CAND`` candidates as the planner does (its ``_uniform``, from fixed seeds, the
same for every state). For each it records the share passing the filter (each probability at least ``P_MIN``), the
share of calls that would fall short of the planner's ``N_PICK`` and fill from the rest, and the share of passing
candidates above the mineral-burden cap, a rule of the composition (``bo7.AL_MBS_MAX``), not the truth. Each state is
scored with both modes' filters on the same rows: a copy of the planner with ``noise_mode`` set and fresh fits of that
mode's kind (``bo7.Fit`` for both quantities, the crack one ``noisefix606.FixedNoiseFit`` in the new mode), fitted to
the state's rows, so that a difference is the filter's and not the state's. The truth is not read. Everything is simulated."""
import copy
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, ".")
sys.path.insert(0, "out/twin6/checks/acqopt591/round8")
import twin                                               # noqa: E402,F401
from twin import ckpt6                                    # noqa: E402
from twin.opt import arms606, bofn7, bo7, calphad7, arms_s0   # noqa: E402

bofn7.install(); arms606.install(); calphad7.install(); arms_s0.install(screen="pilot")
DL, OUT = Path(sys.argv[1]), Path(sys.argv[2])
RUN = 52906387435
CALLS, SEED0 = 24, 606


def inner(p):
    while hasattr(p, "inner"):
        p = p.inner
    return p


def score(pol, v, mode):
    from twin.opt import noisefix606 as NF
    q = copy.deepcopy(pol)
    q.noise_mode = mode
    q.fits = {k: bo7.Fit(k, "gp", (q.REFIT_GROWTH_BY or {}).get(k, q.REFIT_GROWTH), q.REFIT_MIN,
                         seed=int(q.seed) * 31 + i) for i, k in enumerate(("log_por", "log_crack"))}
    if mode == "fixed":
        f = q.fits["log_crack"]
        q.fits["log_crack"] = NF.FixedNoiseFit(f.name, "gp", f.growth, f.n_min, seed=f.seed)
    mrow = bo7.mbs_row(q.dom)
    k = q.N_PICK
    tot = dict(cands=0, passed=0, short=0, over_cap_passed=0, over_cap_drawn=0, calls=CALLS, picks=0,
               over_cap_picks=0, picks_from_fallback=0, fallback_mean_p=[])
    for c in range(CALLS):
        cand = q._uniform(q.N_CAND, SEED0 + c)
        Z = np.array([q.dom.from_design(d) for d in cand])
        P = q.p_pass(v, Z)
        ok = (P >= q.P_MIN).all(1)
        over = (Z[:, :q.dom.E] * mrow).sum(1) > bo7.AL_MBS_MAX + bo7.AL_MBS_TOL
        tot["cands"] += len(cand)
        tot["passed"] += int(ok.sum())
        tot["short"] += int(ok.sum() < k)
        tot["over_cap_passed"] += int((ok & over).sum())
        tot["over_cap_drawn"] += int(over.sum())
        # the call's picks, as ``RandomFiltered.propose`` makes them: passing ones in a random order, then the rest
        # by the product of the three probabilities
        order = np.random.default_rng([SEED0 + c, 8]).permutation(len(cand))
        pick = [i for i in order if ok[i]][:k]
        nf = 0
        if len(pick) < k:
            rest = sorted((i for i in range(len(cand)) if not ok[i]), key=lambda i: -float(np.prod(P[i])))
            fill = rest[:k - len(pick)]
            nf = len(fill)
            tot["fallback_mean_p"] += [float(np.prod(P[i])) for i in fill]
            pick += fill
        tot["picks"] += len(pick)
        tot["picks_from_fallback"] += nf
        tot["over_cap_picks"] += int(sum(over[i] for i in pick))
    fp = tot.pop("fallback_mean_p")
    tot["fallback_p_product_mean"] = float(np.mean(fp)) if fp else None
    return tot


res = []
for s in (0, 1):
    for day in (120, 240):
        for variant in ("", "_pn"):
            name = f"conventional_random_filtered{variant}_s{s}"
            p = DL / str(RUN) / f"stage0-{name}" / f"{name}.d{day}.ckpt.xz"
            if not p.exists():
                print("missing", p)
                continue
            st = ckpt6.load(p)
            camp = st["tw"].campaigns["flaime_al"]
            pol = inner(camp.policy)
            v = camp.view(st["tw"]._loop["g"])
            caps = list(pol.dom.cap_labels)
            for mode in ("fixed", "pilot"):
                r = dict(run=name, seed=s, day=day, state=("new" if not variant else "pilot"), filter=mode,
                         region_caps=caps, **score(pol, v, mode))
                res.append(r)
                print(json.dumps(r), flush=True)
OUT.write_text(json.dumps(res, indent=1))
