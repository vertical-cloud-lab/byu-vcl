"""Round 6e's planning rates for the consumables (``twin/round6c.py`` ``CONS_USE``), from round 6d's pilot.

    python out/twin6/checks/r6e/cons_use.py        # cons_use.json and cons_use.md beside it; exits 1 if CONS_USE differs

Sterling (PR 427, 2026-12-09): 'plan each one's reorder point and order size from the lab's own rate of use, not from
metal's cap.' For each lab, campaign and consumable this reads the weekly use (``r6.stock[campaign].use_weekly``) of
round 6d's two five-year ``main`` runs (``../r6c/pilot_6d/pilot_rows.jsonl.xz``: the heuristic on aluminum and the
funnel on copper, seeds 0 and 1, every switch on, HPC scale 1) and takes the most used in any 52 weeks, a day, the
larger of the two seeds. Beside it: the five-year mean, round 6d's planning rate at t = 0 (1.5 times tier 1's busiest
month, capped at the full rate) and the ratio. Everything is simulated.
"""
from __future__ import annotations

import json
import lzma
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ROWS = HERE.parent / "r6c" / "pilot_6d" / "pilot_rows.jsonl.xz"
CONS = ("argon", "bn_nozzle", "bn_spray", "cc_plate", "crucible_coated")
LAB = {"vertical": "automated", "conventional": "conventional"}


def main():
    sys.path.insert(0, str(ROOT))
    from twin import round6c as R6C
    use, mean, d6d = {}, {}, {}
    seeds = {}
    for line in lzma.open(ROWS, "rt"):
        r = json.loads(line)
        if r.get("label") != "main":
            continue
        lab, s = r["cfg"]["lab"], r["cfg"]["seed"]
        seeds.setdefault(lab, []).append(s)
        days = float(r["days_run"])
        for k, st in r["r6"]["stock"].items():
            items = r["r6"]["r6c"]["consumables"]["campaigns"][k]["items"]
            for it in CONS:
                w = (st.get("use_weekly") or {}).get(it)
                if not w:
                    continue
                w = np.asarray(w, float)
                busiest = float(np.convolve(w, np.ones(52), "valid").max()) / 364.0
                u = use.setdefault(lab, {}).setdefault(k, {})
                u[it] = max(u.get(it, 0.0), round(busiest, 4))
                m = mean.setdefault(lab, {}).setdefault(k, {})
                m[it] = max(m.get(it, 0.0), round(float(items[it]["used"]) / days, 4))
                d6d.setdefault(lab, {}).setdefault(k, {})[it] = items[it].get("rate_d")
    same = use == R6C.CONS_USE
    out = dict(what=__doc__.strip().splitlines()[0], made_by="python out/twin6/checks/r6e/cons_use.py",
               source=str(ROWS.relative_to(HERE.parents[1])), seeds=seeds, busiest_52_weeks_per_day=use,
               five_year_mean_per_day=mean, round6d_planning_rate_t0=d6d, equals_round6c_CONS_USE=same)
    (HERE / "cons_use.json").write_text(json.dumps(out, indent=1) + "\n")
    L = ["# Round 6e's planning rates for the consumables", "",
         "Made by `python out/twin6/checks/r6e/cons_use.py` from round 6d's pilot (`../r6c/pilot_6d/`, the two "
         "five-year `main` runs of each lab, seeds 0 and 1). Units a day: argon cylinders, plates, hBN nozzles, "
         "BN spray cans, coated crucibles. The planning rate (`twin/round6c.py` `CONS_USE`) is the most used in any "
         f"52 weeks, the larger seed; equal to `CONS_USE`: {'yes' if same else 'NO'}. Everything is simulated.", "",
         "| Lab | Campaign | Item | Busiest 52 weeks (round 6e's rate) | Five-year mean | Round 6d's rate | "
         "Round 6e / 6d |", "|---|---|---|---|---|---|---|"]
    for lab in use:
        for k in use[lab]:
            for it, v in sorted(use[lab][k].items()):
                old = d6d[lab][k].get(it)
                L.append(f"| {LAB[lab]} | {k} | {it} | {v:.4f} | {mean[lab][k][it]:.4f} | "
                         f"{old if old is None else f'{old:.4f}'} | {'' if not old else f'{v / old:.2f}'} |")
    (HERE / "cons_use.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
