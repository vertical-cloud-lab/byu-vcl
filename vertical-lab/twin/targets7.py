"""Round 7 (issue 591; audit 594 row 5): each seed's own targets and oracle, at tuned settings.

Round 6's targets (``bench2.targets``) come from ``out/twin2/oracle.json``: seed 0's truth, every reference alloy at
24 process settings, the oracle's hill climb on 8. Audit 594 found T1 (the best reference) at 0.4232 where
Al-Mn-Cr-Zr reaches 0.7723 at tuned settings, and runs credited with T1 for alloys worse than references they had
tested themselves. Here, per seed (``oracle._camp(key, seed)``: that seed's truth), as ``oracle.main`` does but with
``N_PROC`` settings (the default and 399 random print or deposit settings) for every reference and for the oracle's
refinement and climb:

* T1: the best reference alloy's true utility at its best of the settings;
* the oracle: random designs at 12 of the settings, the best 40 at all of them, then a hill climb at 48 (round 6: 8)
  and its end point re-tuned at all of them;
* T2: halfway from T1 to the oracle.

``a7.targets`` (twin/round6c.py) makes ``bench6.simulate`` use these; off, round 6's targets, so old rows reproduce.
Results are cached under ``out/twin6/targets7/``. Everything is simulated.

    python -m twin.targets7 SEED [SEED ...]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

N_PROC = 400
N_RANDOM, N_BASE, N_REFINE, N_CLIMB, N_CLIMB_PROC = 1500, 12, 40, 300, 48
CACHE = Path(__file__).resolve().parent.parent / "out" / "twin6" / "targets7"


def compute(seed: int, n_proc: int = N_PROC, n_random: int = N_RANDOM, n_climb: int = N_CLIMB) -> dict:
    from twin import oracle, spaces
    out = dict(seed=int(seed), n_proc=int(n_proc), n_random=int(n_random), n_climb=int(n_climb), campaigns={})
    for key in ("flaime_al", "onr_cu"):
        camp = oracle._camp(key, seed)
        sp = camp.space
        procs = oracle.proc_grid(key, n_proc, np.random.default_rng(1))
        refs = {}
        for name, wt in spaces.REFERENCE[key].items():
            d = {e: wt.get(e, 0.0) for e in sp.elements}
            u, det = oracle.true_utility(camp, d, procs, np.random.default_rng(2))
            refs[name] = dict(utility=round(float(u), 4), proc=det["proc"] if det else None)
        sota = max(refs, key=lambda k: refs[k]["utility"])
        ds = sp.sample(n_random, seed=7)
        us = np.array([oracle.true_utility(camp, d, procs[:N_BASE], np.random.default_rng(3))[0] for d in ds])
        best_u, best_d = -1.0, None
        for j in np.argsort(-us)[:N_REFINE]:
            u, det = oracle.true_utility(camp, ds[j], procs, np.random.default_rng(4))
            if u > best_u:
                best_u, best_d = float(u), ds[j]
        cur = dict(best_d)                       # the climb compares at its own settings, the end re-tuned at all
        cur_u = float(oracle.true_utility(camp, cur, procs[:N_CLIMB_PROC], np.random.default_rng(6))[0])
        r = np.random.default_rng(5)
        ne = len(sp.elements)
        for _ in range(n_climb):
            uvec = sp.encode(cur)
            uvec[:ne] = np.clip(uvec[:ne] + r.normal(0, 0.05, ne) * (r.random(ne) < 0.3), 0, 1)
            cand = sp.decode(uvec)
            if sp.check(cand):
                continue
            u, _ = oracle.true_utility(camp, cand, procs[:N_CLIMB_PROC], np.random.default_rng(6))
            if u > cur_u:
                cur, cur_u = cand, float(u)
        end_u = float(oracle.true_utility(camp, cur, procs, np.random.default_rng(6))[0])
        cur, cur_u = (cur, end_u) if end_u >= best_u else (dict(best_d), best_u)
        t1 = refs[sota]["utility"]
        out["campaigns"][key] = dict(references=refs, sota=sota, T1=t1, oracle=round(cur_u, 4),
                                     T2=round(t1 + 0.5 * (cur_u - t1), 4),
                                     oracle_design={k: round(float(v), 4) for k, v in cur.items()})
    return out


def targets(seed: int) -> dict:
    """``bench2.targets``'s shape ({"T1": {campaign: u}, "T2": ...}) for one seed, from the cache (computed if absent)."""
    p = CACHE / f"seed{int(seed)}.json"
    if p.exists():
        o = json.loads(p.read_text())
    else:
        o = compute(seed)
        CACHE.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(o, indent=1))
    return {t: {k: o["campaigns"][k][t] for k in o["campaigns"]} for t in ("T1", "T2")}


if __name__ == "__main__":
    for s in sys.argv[1:]:
        print(s, json.dumps(targets(int(s))), flush=True)
