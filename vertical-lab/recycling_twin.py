#!/usr/bin/env python3
"""The twin's side of issue 542 (recycling), run against a checkout of PR #427's branch (claude/twin-round6).

    python3 recycling_twin.py lots <twin>/vertical-lab/out/twin6/events out/recycling/twin_lots.json
    python3 recycling_twin.py sens <dir of driver runs> out/recycling/twin_sens.json

``lots``: lot statistics from PR #427's committed event logs (round 6, 730 days, 16 seeds an arm): per arm and
campaign, atomizer runs, lots, compositions, prints and DED deposits, and the share of runs with an earlier run of the
same composition (the runs in-loop revert can feed). recycling.py reads the result; it needs numpy only.

``sens``: the revert switch's sensitivity (out/recycling/twin_sens.json). Each run is one call of the driver in
out/recycling/twin_driver.py, in a PR #427 tree with out/recycling/twin_revert_427.patch applied, on round 6c's grid
settings (generous stock, r6c and dec4 on, the fast policy, two years); each summary is committed beside it under
out/recycling/twin_sens/. Per run and campaign: runs and compositions (from the event log's atomizer bookings), the
metal charged and bought, the revert share, what it saved and stranded, the runs it failed, and the outcomes (the best
new alloy, new alloys, builds, waits).
"""
import collections
import glob
import json
import lzma
import os
import re
import sys
import numpy as np

METAL = {"flaime_al": None, "onr_cu": None}   # every stock item but these is metal for a charge or a blend
NOT_METAL = {"argon", "build_plate", "cc_plate", "crucible_coated", "bn_nozzle", "ded_substrate", "bn_spray"}
CHARGE_G = {"flaime_al": 158.12, "onr_cu": 1239.75}


def sens(src, out):
    rows = []
    for f in sorted(glob.glob(os.path.join(src, "*.summary.json"))):
        sm = json.load(open(f))
        rid = sm["run_id"]
        ev = json.loads(lzma.decompress(open(f.replace(".summary.json", ".events.json.xz"), "rb").read()))
        opts = sm["cfg"]["opts"]
        row = dict(run_id=rid, lab=sm["cfg"]["lab"], seed=sm["cfg"]["seed"], days=sm["cfg"]["days"],
                   revert=opts.get("revert") or "off", events_sha256=sm["events_sha256"], cpu_s=sm["cpu_s"],
                   campaigns={})
        ro = (sm.get("readouts") or {}).get("at", {})
        last = ro[max(ro, key=float)] if ro else {}
        for camp in ("flaime_al", "onr_cu"):
            E = [e for e in ev["events"] if e.get("campaign") == camp]
            at = [e for e in E if e.get("station") == "atomizer" and e.get("what") == "atomize"]
            comps = len({e.get("design") for e in at})
            use = ev["round6"]["stock"][camp]["use"]
            metal_kg = sum(sum(q for _, q in v) for k, v in use.items() if k not in NOT_METAL)
            rv = (sm.get("revert") or {}).get(camp)
            c = sm["campaigns"][camp]
            charged = len(at) * CHARGE_G[camp] / 1000 if not rv else rv["charge_g"] / 1000
            bought = charged - (rv["revert_g"] / 1000 if rv else 0.0)
            lc = (last.get("campaigns") or {}).get(camp, {})
            row["campaigns"][camp] = dict(
                runs=len(at), compositions=comps, runs_per_composition=round(len(at) / comps, 3) if comps else None,
                charged_kg=round(charged, 2), bought_for_charges_kg=round(bought, 2),
                bought_per_composition_g=round(1000 * bought / comps, 1) if comps else None,
                metal_items_used_kg=round(metal_kg, 2),
                revert_share=rv["share"] if rv else 0.0, revert_kg=round(rv["revert_g"] / 1000, 2) if rv else 0.0,
                short_kg=round(rv["short_g"] / 1000, 2) if rv else 0.0,
                stranded_kg=round(rv["stranded_g"] / 1000, 2) if rv else 0.0,
                made_kg={k: round(v / 1000, 2) for k, v in rv["made_g"].items()} if rv else {},
                failed_by_revert=rv["failed_by_revert"] if rv else 0, lots_checked=rv["lots_checked"] if rv else 0,
                usd_saved=rv["usd_saved"] if rv else 0.0, best_new=round(c["best_new"], 4),
                n_new_alloys=c["n_new_alloys"], n_lots=c["n_lots"], n_builds=c["n_builds"],
                n_alloys_made=c["n_alloys_made"], spent_usd=round(c["spent"]),
                metal_wait_days=lc.get("metal_wait_days"), other_wait_days=lc.get("other_wait_days"))
        rows.append(row)
    json.dump(dict(what="The twin's revert switch (issue 542, a proposal for PR #427): two-year runs on round 6c's grid "
                        "settings, revert off, solid (heel, oversize, splat, drips) and coarse (with the coarse cut); "
                        "one run each, so outcome differences are within one trajectory's noise.",
                   source="recycling_twin.py sens over " + src, rows=rows), open(out, "w"), indent=1)
    for r in rows:
        for camp, c in r["campaigns"].items():
            print(f"{r['lab']:12s} s{r['seed']} {str(r['revert']):7s} {camp:9s} runs {c['runs']:5d} comps {c['compositions']:4d} "
                  f"bought/comp {c['bought_per_composition_g']} g share {c['revert_share']:.3f} saved ${c['usd_saved']:,.0f} "
                  f"stranded {c['stranded_kg']} kg fail+ {c['failed_by_revert']} best {c['best_new']} new {c['n_new_alloys']} "
                  f"builds {c['n_builds']} wait {c['other_wait_days']}")


if len(sys.argv) >= 4 and sys.argv[1] == "sens":
    sens(sys.argv[2], sys.argv[3])
    sys.exit(0)
if len(sys.argv) < 4 or sys.argv[1] != "lots":
    sys.exit(__doc__)
src = sys.argv[2]
out = sys.argv[3]
arms = collections.defaultdict(lambda: collections.defaultdict(list))
for f in sorted(glob.glob(os.path.join(src, "*.json.xz"))):
    name = os.path.basename(f)[:-len(".json.xz")]
    m = re.match(r"(r6c?)_(vertical|conventional)_(\w+?)_(fast|bofn3|pkgfn3)_(\w+?)_s(\d+)", name)
    if not m:
        continue
    rnd, lab, plan, pol, stock, seed = m.groups()
    ev = json.loads(lzma.decompress(open(f, "rb").read()))
    days = ev["meta"].get("horizon_days")
    for camp in ("flaime_al", "onr_cu"):
        E = [e for e in ev["events"] if e.get("campaign") == camp]
        at = [e for e in E if e.get("station") == "atomizer" and e.get("what") == "atomize"]
        runs_by_design = collections.Counter(e.get("design") for e in at)
        runs_by_lot = collections.Counter(e.get("sample") for e in at)
        lots_by_design = collections.defaultdict(set)
        for e in at:
            lots_by_design[e.get("design")].add(e.get("sample"))
        # LPBF prints and DED deposits: one booking per part at the printing station
        prints = {(e.get("design"), e.get("sample")) for e in E if e.get("what") == "print" and
                  str(e.get("station", "")).startswith("utah_midi")}
        ded = collections.Counter(e.get("what") for e in E if str(e.get("station", "")).startswith("utah_mxlab")
                                  and e.get("what") in ("preplaced", "blown_small", "blown_large", "blend_ded"))
        promote = {e.get("design") for e in E if e.get("what") == "promote"}
        n_runs = len(at)
        n_comp = len(runs_by_design)
        arms[f"{rnd}_{lab}_{pol}_{stock}"][camp].append(dict(
            seed=int(seed), days=days, runs=n_runs, lots=len(runs_by_lot), compositions=n_comp,
            runs_per_lot=dict(collections.Counter(runs_by_lot.values())),
            runs_per_composition=dict(collections.Counter(runs_by_design.values())),
            lots_per_composition=dict(collections.Counter(len(v) for v in lots_by_design.values())),
            share_with_earlier=(1 - n_comp / n_runs) if n_runs else None,
            share_with_earlier_in_lot=(1 - len(runs_by_lot) / n_runs) if n_runs else None,
            prints=len(prints), ded=dict(ded), promoted=len(promote)))
res = {}
for arm, camps in sorted(arms.items()):
    res[arm] = {}
    for camp, rows in camps.items():
        def m(k):
            v = [r[k] for r in rows if r[k] is not None]
            return round(float(np.mean(v)), 4) if v else None
        rpl = collections.Counter()
        rpc = collections.Counter()
        for r in rows:
            rpl.update({int(k): v for k, v in r["runs_per_lot"].items()})
            rpc.update({int(k): v for k, v in r["runs_per_composition"].items()})
        res[arm][camp] = dict(seeds=len(rows), days=rows[0]["days"], runs=m("runs"), lots=m("lots"),
                              compositions=m("compositions"), prints=m("prints"), promoted=m("promoted"),
                              share_with_earlier=m("share_with_earlier"),
                              share_with_earlier_in_lot=m("share_with_earlier_in_lot"),
                              share_range=[round(min(r["share_with_earlier"] or 0 for r in rows), 3),
                                           round(max(r["share_with_earlier"] or 0 for r in rows), 3)],
                              runs_per_lot={k: rpl[k] for k in sorted(rpl)},
                              runs_per_composition={k: rpc[k] for k in sorted(rpc)},
                              ded={k: round(float(np.mean([r["ded"].get(k, 0) for r in rows])), 1)
                                   for k in sorted({k for r in rows for k in r["ded"]})})
json.dump(dict(what="Lot statistics from PR #427's event logs (out/twin6/events at 8abda27): per arm (round, lab, "
                    "policy, stock) and campaign, the mean over seeds of atomizer runs, lots, compositions, prints; "
                    "the share of runs with an earlier run of the same composition (the runs in-loop revert can "
                    "feed), in all and within the lot; runs per lot and per composition, summed over seeds.",
               source="recycling_twin.py lots (issue 542) over " + src, arms=res), open(out, "w"), indent=1)
for arm, camps in res.items():
    for camp, r in camps.items():
        print(f"{arm:38s} {camp:10s} runs {r['runs']:7.1f} comps {r['compositions']:7.1f} share {r['share_with_earlier']} "
              f"in-lot {r['share_with_earlier_in_lot']} rpl {dict(list(r['runs_per_lot'].items())[:6])}")
