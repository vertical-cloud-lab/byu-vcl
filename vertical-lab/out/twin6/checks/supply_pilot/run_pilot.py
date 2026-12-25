"""The supply limit's pilot (twin/round6b.py ``SUPPLY``; ``opts['supply']``): one seed, as the Dec 4 pilot ran.

    cd vertical-lab && python out/twin6/checks/supply_pilot/run_pilot.py        # the four runs, two at a time

The heuristic (aluminium) and funnel (copper), **lean** stock, seed 0, one year at HPC scale 1, all five Dec 4 switches
on (round 6b, as tier 1b runs), in both labs, without and with ``supply=28``. Each run is its own pinned interpreter
(``one``); the rows go to ``pilot.jsonl``, the summary to ``supply_pilot.json`` and ``supply_pilot.md`` beside this
file. ``why_waits.py`` then labels every wait of the same runs (``why_waits.json``), and ``summarize`` adds its table;
the paragraphs under it (``WHAT``) are written for these rows (twin tree ``5b03845``). One seed of the cheap policies
is a preview, not a result. Everything is simulated.

    python out/twin6/checks/supply_pilot/why_waits.py && python out/twin6/checks/supply_pilot/run_pilot.py summarize
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
VL = HERE.parents[3]                                   # vertical-lab/
ROWS = HERE / "pilot.jsonl"
DAYS, SCALE, SEED, POLICY, STOCK = 365, 1, 0, "fast", "lean"
RUNS = [(lab, sup) for lab in ("vertical", "conventional") for sup in (0, 28)]
CAMPS = ("flaime_al", "onr_cu")
CN = {"flaime_al": "aluminium", "onr_cu": "copper"}
LN = {"vertical": "automated", "conventional": "conventional"}
OWN = ("stock", "consumables", "partners_services")


def one(lab: str, sup: str) -> dict:
    os.environ.setdefault("TWIN6_OUT", "/tmp/twin6_supply_pilot")
    sys.path.insert(0, str(VL))
    from twin import bench6 as B
    plan = "parallel" if lab == "vertical" else "external"
    kw = dict(days=DAYS, hpc=dict(scale=SCALE))
    if float(sup) > 0:
        kw["supply"] = float(sup)
    cfg = B._cfg(lab, plan, POLICY, STOCK, SEED, **kw)
    c0 = time.process_time()
    out, tw = B.simulate(cfg)
    r6 = out["r6"]
    d4 = r6["dec4"]
    camps = {}
    for k in CAMPS:
        c = out["campaigns"][k]
        so = tw.campaigns[k].stockouts                       # every charge that waited: (day, items short, wait)
        longest = max(so, key=lambda x: x[2]) if so else None
        st = r6["stock"][k]
        camps[k] = dict(
            best_new=c["best_new"], n_lots=c["n_lots"], n_builds=c["n_builds"], n_new_alloys=c["n_new_alloys"],
            to_T={t: (v or {}).get("day") for t, v in c["spend_to_target"].items()},
            own_usd={cat: r6["spend"]["totals"]["campaigns"][k][cat] for cat in OWN + ("stages",)},
            stock=dict(n_charges=st["n_charges"], n_stockouts=st["n_stockouts"], wait_mean_d=st["wait_mean_d"],
                       wait_p90_d=st["wait_p90_d"], days_waited=st["days_waited"],
                       waits_over_28d=sum(1 for x in so if x[2] > 28.0),
                       waits_over_90d=sum(1 for x in so if x[2] > 90.0),
                       longest_wait_d=None if longest is None else longest[2],
                       longest_admitted_d=None if longest is None else longest[0],
                       longest_items=None if longest is None else list(longest[1])),
            latest_start_after_end_d=round(d4["queue"]["latest_start_d"].get(k, 0.0) - DAYS, 1)
            if k in d4["queue"]["latest_start_d"] else None,
            bookings_past_end=d4["queue"]["bookings_past_horizon"].get(k, 0),
            queue_refused=d4["queue"]["refused"].get(k, {}),
            supply_refused=(d4.get("supply") or {}).get("refused", {}).get(k, {}))
    return dict(run_id=B.run_id(cfg), lab=lab, supply=float(sup), cpu=round(time.process_time() - c0, 1),
                supply_on=bool(d4.get("supply")), campaigns=camps, twin_tree=out["code"].get("twin_tree"),
                twin_dirty=out["code"].get("twin_dirty"))


def run_all(workers=2):
    env = dict(os.environ, TWIN_PIN="portable", PYTHONHASHSEED="0", TWIN6_OUT="/tmp/twin6_supply_pilot")
    ROWS.write_text("")

    def go(spec):
        lab, sup = spec
        p = subprocess.run([sys.executable, str(Path(__file__).resolve()), "one", lab, str(sup)], env=env, cwd=VL,
                           capture_output=True, text=True)
        if p.returncode != 0:
            raise RuntimeError(f"{spec}: {p.stderr[-1500:]}")
        row = json.loads(p.stdout.strip().splitlines()[-1])
        with ROWS.open("a") as fh:
            fh.write(json.dumps(row) + "\n")
        print(spec, row["cpu"], "s", flush=True)
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(go, RUNS))


def _d(v):
    return "not in the year" if v is None else f"{v:.0f}"


def _why():
    """The wait classification (why_waits.py), keyed (lab, on), or {} before it has run."""
    p = HERE / "why_waits.json"
    if not p.exists():
        return {}
    return {(r["lab"], r["supply"] > 0): r["by"] for r in json.loads(p.read_text())["runs"]}


WHAT = """**What it changes.** The limit does what it says for a lot that would queue behind an order already open:
with it, no lot waits more than 56 days for metal that is on order (the atomizer plates' quoted lead; without it, up
to 143 days in the automated lab and 168 in the conventional one), and the policies are told "capacity" 216 to 3,697
times a campaign instead. Charges that wait more than 90 days fall by half or more in three of the four campaigns,
and the latest booking comes 61 to 94 days earlier. It does not end waits of months. Every wait over 90 days that is
left is set by a fresh order, the lab's own new order at a random lead, which the limit never refuses (mostly the
atomizer plates, quoted at 56 days with a geometric spread of 1.8, and copper's hBN nozzles), or by a redo's new cup
after a failed run, which it does not probe. So the year still books work 76 to 236 days past its end.

In the automated lab it costs aluminium most of its year: 419 lots become 81, 147 new alloys tested become 29, and
the first target comes on day 287 instead of 183 while the higher one (day 192 without the limit) is not reached.
Without the limit, 702 of that campaign's lot charges waited for stock and enough of them still ran in the year to
reach both targets. Round 5's lean rule (`Stores.ensure`), which the limit's probe mirrors, readies a charge at the
earliest open order's arrival even when earlier charges have spoken for that order, which is generous to the run
without the limit. Copper reaches both targets on day 364 with the limit and neither without: one day from the end,
on one seed. The conventional lab barely moves: aluminium makes 65 lots, then 70, and its first target comes on day
176, then 185; copper makes 14, then 15, and reaches no target either way."""


def summarize():
    rows = [json.loads(l) for l in ROWS.read_text().splitlines() if l.strip()]
    by = {(r["lab"], r["supply"] > 0): r for r in rows}
    why = _why()
    out = dict(what="the supply limit (twin/round6b.py SUPPLY) on one seed: heuristic + funnel, lean stock, seed 0, "
                    f"{DAYS} days, HPC scale {SCALE}, all five Dec 4 switches on; off = no supply limit, on = "
                    "supply=28 (an open order more than 28 days out, or the item's quoted lead if longer, holds a lot "
                    "or a blend screen back). Everything is simulated.", runs=rows)
    trees = sorted({(r["twin_tree"] or "")[:7] + (" (dirty)" if r["twin_dirty"] else "") for r in rows})
    L = ["# The supply limit: a one-seed pilot", "",
         f"Made by `run_pilot.py` beside this file (the rows are `pilot.jsonl`; twin tree {', '.join(trees)}). The "
         f"heuristic (aluminium) and funnel (copper), **lean stock**, seed 0, one year at HPC scale 1, all five Dec 4 "
         f"switches on (round 6b, as tier 1b runs), without and with the supply limit (`supply=28`, "
         f"twin/round6b.py `SUPPLY`). Each cell is without → with. One seed of the cheap policies is a preview, not "
         f"a result. Everything is simulated.", "",
         "| Lab | Campaign | Charges that waited for stock, > 28 d / > 90 d | Longest wait, d (day charged) | "
         "Latest booking, days after the year | First target (T1), day | Higher target (T2), day | Lots | "
         "New alloys tested | Own spend | Refused by the limit |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for lab in ("vertical", "conventional"):
        a, b = by.get((lab, False)), by.get((lab, True))
        if not (a and b):
            continue
        for k in CAMPS:
            x, y = a["campaigns"][k], b["campaigns"][k]
            sx, sy = x["stock"], y["stock"]
            ox, oy = sum(x["own_usd"][c] for c in OWN), sum(y["own_usd"][c] for c in OWN)

            def lw(s):
                return "-" if s["longest_wait_d"] is None else f"{s['longest_wait_d']:.0f} ({s['longest_admitted_d']:.0f})"
            L.append(f"| {LN[lab]} | {CN[k]} | {sx['waits_over_28d']} / {sx['waits_over_90d']} → "
                     f"{sy['waits_over_28d']} / {sy['waits_over_90d']} | {lw(sx)} → {lw(sy)} | "
                     f"{_d(x['latest_start_after_end_d'])} → {_d(y['latest_start_after_end_d'])} | "
                     f"{_d(x['to_T']['T1'])} → {_d(y['to_T']['T1'])} | {_d(x['to_T']['T2'])} → {_d(y['to_T']['T2'])} | "
                     f"{x['n_lots']} → {y['n_lots']} | {x['n_new_alloys']} → {y['n_new_alloys']} | "
                     f"${ox / 1e3:,.0f}k → ${oy / 1e3:,.0f}k | {sum(y['supply_refused'].values())} |")
    if why:
        def g(b, camp, key, f="over_90d"):
            return (b.get(camp, {}).get(key) or {}).get(f, 0)

        def mx(b, camp):
            v = (b.get(camp, {}).get("lot charge, an open order") or {}).get("max_d")
            return "-" if v is None else f"{v:.0f}"
        L += ["", "**Where the waits over 90 days come from** (`why_waits.py`, `why_waits.json`: the same four runs, every "
                  "charge that waited labelled by where it was drawn and by what set its wait).", "",
              "| Lab | Campaign | Lots behind an open order | Lots on their own fresh order | Redo cups | Longest a lot "
              "waited behind an open order, d |", "|---|---|---|---|---|---|"]
        for lab in ("vertical", "conventional"):
            a, b = why.get((lab, False)), why.get((lab, True))
            if not (a and b):
                continue
            for k in CAMPS:
                ro = [g(x, k, "redo cup, a fresh order") + g(x, k, "redo cup, an open order") for x in (a, b)]
                L.append(f"| {LN[lab]} | {CN[k]} | {g(a, k, 'lot charge, an open order')} → "
                         f"{g(b, k, 'lot charge, an open order')} | {g(a, k, 'lot charge, a fresh order')} → "
                         f"{g(b, k, 'lot charge, a fresh order')} | {ro[0]} → {ro[1]} | {mx(a, k)} → {mx(b, k)} |")
        L += ["", WHAT]
    L += ["", "CPU seconds: " + "; ".join(f"{LN[r['lab']]} {'on' if r['supply'] else 'off'} {r['cpu']:.0f}"
                                         for r in rows) + "."]
    out["table_md"] = "\n".join(L)
    (HERE / "supply_pilot.json").write_text(json.dumps(out, indent=1) + "\n")
    (HERE / "supply_pilot.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1:2] == ["one"]:
        print(json.dumps(one(sys.argv[2], sys.argv[3])))
    elif sys.argv[1:2] == ["summarize"]:
        summarize()
    else:
        run_all()
        summarize()
