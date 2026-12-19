"""Round 6e's planning rates for the consumables (``twin/round6c.py`` ``CONS_USE``): each lab's own use, by policy.

    python out/twin6/checks/r6e/cons_use.py        # cons_use.json and cons_use.md beside it; exits 1 if CONS_USE differs

Sterling (PR 427, 2026-12-09): 'plan each one's reorder point and order size from the lab's own rate of use, not from
metal's cap.' For each lab, campaign, policy and consumable this takes the most the campaign used in any 52 weeks
(its weekly use, ``r6.stock[campaign].use_weekly``, summed over 52 weeks, a day) in every run measured with that
policy:

* tier 1's 192 two-year runs (``../../runs/arms_pre.jsonl.xz``: 32 a lab and policy, 16 seeds and both stock rules),
  whose consumables were on round 5's reorder rule, so they sometimes waited;
* for the heuristic (aluminum) and the funnel (copper, ``tiered``), round 6d's pilot too
  (``../r6c/pilot_6d/pilot_rows.jsonl.xz``: the two five-year ``main`` runs of each lab, the consumables never waiting).

It is never above the full rate (``round6c.full_rate_cons``: the atomizer running that campaign every cycle): tier 1
booked work without an end (notes 12.5, 13.2) and took the consumables when it booked, so its busiest year can exceed
what the atomizer could use. A policy nothing measured (``*``) takes the most of the three. Beside each: round 6d's
rate at t = 0 (1.5 times tier 1's busiest month, capped at 1.5 times the full rate). Everything is simulated.
"""
from __future__ import annotations

import json
import lzma
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
TIER1 = HERE.parents[1] / "runs" / "arms_pre.jsonl.xz"
PILOT = HERE.parent / "r6c" / "pilot_6d" / "pilot_rows.jsonl.xz"
CONS = ("argon", "bn_nozzle", "bn_spray", "cc_plate", "crucible_coated")
LAB = {"vertical": "automated", "conventional": "conventional"}
FAST = {"flaime_al": "heuristic", "onr_cu": "tiered"}           # bench6.pol_names("fast")
ND = 4


def busiest(w) -> float:
    """The most used in any 52 weeks of a weekly series, a day (the whole series if shorter)."""
    w = np.asarray(w, float)
    if len(w) >= 52:
        return float(np.convolve(w, np.ones(52), "valid").max()) / 364.0
    return float(w.sum()) / (7.0 * max(len(w), 1))


def measure() -> tuple:
    """(lab, campaign, policy, item) -> [(source, busiest)], and round 6d's rates at t = 0."""
    out, d6d = {}, {}
    with lzma.open(TIER1, "rt") as fh:
        for line in fh:
            r = json.loads(line)
            cfg = r["cfg"]
            pols = {"flaime_al": cfg["policy"], "onr_cu": cfg["policy"]} if cfg["policy"] != "fast" else FAST
            for k, st in r["r6"]["stock"].items():
                for it in CONS:
                    w = (st.get("use_weekly") or {}).get(it)
                    if w:
                        out.setdefault((cfg["lab"], k, pols[k], it), []).append(("tier1", busiest(w)))
    with lzma.open(PILOT, "rt") as fh:
        for line in fh:
            r = json.loads(line)
            if r.get("label") != "main":
                continue
            lab = r["cfg"]["lab"]
            for k, st in r["r6"]["stock"].items():
                items = r["r6"]["r6c"]["consumables"]["campaigns"][k]["items"]
                for it in CONS:
                    w = (st.get("use_weekly") or {}).get(it)
                    if w:
                        out.setdefault((lab, k, FAST[k], it), []).append(("r6d_pilot", busiest(w)))
                    if it in items:
                        d6d.setdefault(lab, {}).setdefault(k, {})[it] = items[it].get("rate_d")
    return out, d6d


def table(meas) -> dict:
    sys.path.insert(0, str(ROOT))
    from twin import round6c as R6C
    use = {}
    for (lab, k, pol, it), v in sorted(meas.items()):
        cap = R6C.full_rate_cons(lab, k).get(it)
        b = max(x[1] for x in v)
        use.setdefault(lab, {}).setdefault(k, {}).setdefault(pol, {})[it] = round(min(b, cap) if cap else b, ND)
    for lab in use:
        for k in use[lab]:
            star = {}
            for pol, d in use[lab][k].items():
                for it, x in d.items():
                    star[it] = max(star.get(it, 0.0), x)
            use[lab][k]["*"] = star
    return use


def main():
    sys.path.insert(0, str(ROOT))
    from twin import round6c as R6C
    meas, d6d = measure()
    use = table(meas)
    same = use == R6C.CONS_USE
    detail = {f"{lab}/{k}/{pol}/{it}": dict(tier1_max=round(max((x[1] for x in v if x[0] == "tier1"), default=0), ND),
                                            r6d_pilot_max=round(max((x[1] for x in v if x[0] == "r6d_pilot"),
                                                                    default=0), ND),
                                            runs=len(v), full_rate=round(R6C.full_rate_cons(lab, k).get(it) or 0, ND))
              for (lab, k, pol, it), v in sorted(meas.items())}
    out = dict(what=__doc__.strip().splitlines()[0], made_by="python out/twin6/checks/r6e/cons_use.py",
               sources=[str(TIER1.relative_to(HERE.parents[1])), str(PILOT.relative_to(HERE.parents[1]))],
               cons_use=use, detail=detail, round6d_planning_rate_t0=d6d, equals_round6c_CONS_USE=same)
    (HERE / "cons_use.json").write_text(json.dumps(out, indent=1) + "\n")
    L = ["# Round 6e's planning rates for the consumables: each lab's own use, by policy", "",
         "Made by `python out/twin6/checks/r6e/cons_use.py`. Units a day: argon cylinders, plates, hBN nozzles, BN "
         "spray cans, coated crucibles. Each rate (`twin/round6c.py` `CONS_USE`) is the most the campaign used in "
         "any 52 weeks of every run measured with that policy (tier 1's 32 two-year runs; for the heuristic and the "
         "funnel also round 6d's two five-year pilot runs), never above the full rate (the atomizer running that "
         f"campaign every cycle). Equal to `CONS_USE`: {'yes' if same else 'NO'}. Everything is simulated.", "",
         "| Lab | Campaign | Item | Policy | Tier 1's busiest year (most of 32 runs) | Round 6d's pilot | Full rate | "
         "Round 6e's rate | Round 6d's rate | 6e / 6d |", "|---|---|---|---|---|---|---|---|---|---|"]
    for lab in use:
        for k in use[lab]:
            for it in CONS:
                for pol in sorted(use[lab][k], key=lambda p: (p == "*", p not in FAST.values(), p)):
                    x = use[lab][k][pol].get(it)
                    if x is None:
                        continue
                    d = detail.get(f"{lab}/{k}/{pol}/{it}") or {}
                    old = (d6d.get(lab) or {}).get(k, {}).get(it)
                    L.append(f"| {LAB[lab]} | {k} | {it} | {'any other' if pol == '*' else pol} | "
                             f"{d.get('tier1_max', '-')} | {d.get('r6d_pilot_max') or '-'} | "
                             f"{d.get('full_rate', '-')} | {x} | {old if old is None else round(old, ND)} | "
                             f"{'' if not old else f'{x / old:.2f}'} |")
    (HERE / "cons_use.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    if not same:
        print("\nCONS_USE = " + json.dumps(use))
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
