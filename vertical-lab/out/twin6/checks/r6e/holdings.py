"""What each lab holds of the consumables at t = 0 under round 6e's sizing and round 6d's, for every policy of the grid.

    TWIN_PIN=portable PYTHONHASHSEED=0 python out/twin6/checks/r6e/holdings.py     # holdings.md and holdings.json

Builds each lab's twin at t = 0 (the automated lab's parallel plan and the conventional lab's external one, generous
metal stock, every round 6e switch on, seed 0, HPC scale 1) for the heuristic and funnel ('fast'), BOFN and pKGFN, with
the consumables sized from the lab's own use (``cons_rule`` 'use', the grid's) and with round 6d's rule ('cap'), and
reads each consumable's rule at t = 0 (planning rate, the lead's 99th percentile, reorder point, order-up-to level) and
its opening stock: everything ordered at t = 0 and on the shelf then (for the crucibles, the pool in rotation
included), units and dollars. No day is simulated. The pilot (``../r6c/pilot.md``) has what the heuristic and funnel
then hold at 2, 3 and 5 years. Everything is simulated.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
LABS = {"vertical": "parallel", "conventional": "external"}
LN = {"vertical": "automated", "conventional": "conventional"}
POLS = ("fast", "bofn3", "pkgfn3")
IN = {"argon": "argon (cylinders)", "bn_nozzle": "hBN nozzles", "bn_spray": "BN spray (cans)",
      "cc_plate": "plates", "crucible_coated": "crucibles"}


def opening(lab, pol, rule) -> dict:
    sys.path.insert(0, str(ROOT))
    from twin import bench2 as B2
    from twin import bench6 as B6
    from twin import campaign as C
    from twin import round6 as R6
    from twin import round6c as R6C
    cfg = B6._cfg(lab, LABS[lab], pol, "generous", 0, hpc=dict(scale=1), r6c=True,
                  **({"cons_rule": rule} if rule != "use" else {}))
    specs = {k: C.Spec(k, R6.REFERENCE_USD[k], B2.WIP[k], 0, 1.0, stock="generous") for k in ("flaime_al", "onr_cu")}
    tw = R6C.Twin6c(specs, B6.make_policies(pol, 0), plan=LABS[lab], seed=0, horizon_days=2, opts=cfg["opts"],
                    pol_names=B6.pol_names(pol))
    out = {}
    for k, c in tw.campaigns.items():
        rep = c.cons_report(0.0, full=True)
        for it, x in (rep.get("items") or {}).items():
            if x.get("rule") != "generous":
                continue
            o = [q for q in (x.get("orders") or []) if q[0] == 0.0]
            out.setdefault(k, {})[it] = dict(policy=c._pol_name, rate_d=x.get("rate_d"), lead99_d=x.get("lead99_d"),
                                             reorder_point=x.get("reorder_point"), order_up_to=x.get("order_up_to"),
                                             units=round(sum(q[1] for q in o), 3), usd=round(sum(q[2] for q in o), 2))
    return out


def main():
    rec = {f"{lab}/{pol}/{rule}": opening(lab, pol, rule) for lab in LABS for pol in POLS for rule in ("use", "cap")}
    (HERE / "holdings.json").write_text(json.dumps(dict(what=__doc__.strip().splitlines()[0],
                                                        made_by="python out/twin6/checks/r6e/holdings.py",
                                                        opening=rec), indent=1) + "\n")
    L = ["# What each lab holds of the consumables at t = 0: round 6e's sizing and round 6d's", "",
         "Made by `python out/twin6/checks/r6e/holdings.py`: each lab's twin built at t = 0 (seed 0, every round 6e "
         "switch on), each consumable's rule (planning rate a day, the lead's 99th percentile, reorder point, "
         "order-up-to level) and its opening stock, everything ordered at t = 0 and on the shelf then (for the "
         "crucibles, the pool in rotation included). 'fast' is the heuristic on aluminum and the funnel on copper. "
         "Everything is simulated.", "",
         "## The opening stock's value, all consumables", "",
         "| Lab | Policy | Aluminum: round 6e / 6d | Copper: round 6e / 6d | Both: round 6e / 6d | 6e / 6d |",
         "|---|---|---|---|---|---|"]
    tot = {}
    for lab in LABS:
        for pol in POLS:
            a, b = rec[f"{lab}/{pol}/use"], rec[f"{lab}/{pol}/cap"]
            al = (sum(x["usd"] for x in a.get("flaime_al", {}).values()),
                  sum(x["usd"] for x in b.get("flaime_al", {}).values()))
            cu = (sum(x["usd"] for x in a.get("onr_cu", {}).values()),
                  sum(x["usd"] for x in b.get("onr_cu", {}).values()))
            tot[(lab, pol)] = (al[0] + cu[0], al[1] + cu[1])
            L.append(f"| {LN[lab]} | {pol} | ${al[0] / 1e3:,.0f}k / ${al[1] / 1e3:,.0f}k | "
                     f"${cu[0] / 1e3:,.0f}k / ${cu[1] / 1e3:,.0f}k | ${tot[(lab, pol)][0] / 1e3:,.0f}k / "
                     f"${tot[(lab, pol)][1] / 1e3:,.0f}k | {tot[(lab, pol)][0] / tot[(lab, pol)][1]:.2f} |")
    L += ["", "## Each consumable", "",
          "| Lab | Policy | Campaign | Item | Round 6e: rate a day / reorder point / opening stock (units, $) | "
          "Round 6d: the same | Lead99, d |", "|---|---|---|---|---|---|---|"]
    for lab in LABS:
        for pol in POLS:
            a, b = rec[f"{lab}/{pol}/use"], rec[f"{lab}/{pol}/cap"]
            for k in ("flaime_al", "onr_cu"):
                for it, x in sorted((a.get(k) or {}).items()):
                    y = (b.get(k) or {}).get(it) or {}
                    L.append(f"| {LN[lab]} | {pol} | {'Al' if k == 'flaime_al' else 'Cu'} | {IN.get(it, it)} | "
                             f"{x['rate_d']:.3g} / {x['reorder_point']:,.0f} / {x['units']:,.0f} "
                             f"(${x['usd'] / 1e3:,.1f}k) | {y.get('rate_d', 0):.3g} / {y.get('reorder_point', 0):,.0f} / "
                             f"{y.get('units', 0):,.0f} (${y.get('usd', 0) / 1e3:,.1f}k) | {x['lead99_d']:.0f} |")
    (HERE / "holdings.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
