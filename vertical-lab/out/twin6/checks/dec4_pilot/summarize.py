"""Round 6b's Dec 4 pilot: what each note changes, on cheap runs. Reads pilot.jsonl (run_batch.py's rows), writes
dec4_pilot.json and dec4_pilot.md beside it and the time factor the grid plans with (../dec4_pilot.json).

    cd vertical-lab/out/twin6/checks/dec4_pilot && python summarize.py

The runs: the heuristic (aluminium) and funnel (copper), both labs, both stock rules, **one year** (not two: each run
is cheap enough for the job that made it), at HPC scale 1 (round 5's candidate stream, not the grid's 64x), seeds 0-1
with the notes off (round 6 as tier 1 ran it) and on (all five switches), and seed 0 of the automated lab, stocked, with
one switch on at a time (EBSD left out: these policies never section a part). A preview, not the grid: two seeds, the
cheap policies only, and the queue rule matters most for BOFN and pKGFN, which these runs don't use. Everything is
simulated.

    python run_batch.py pilot.jsonl 2 LAB:STOCK:fast:SEED:365:1:DEC4 ...    # the runs (run_one.py, one each)
"""
from __future__ import annotations

import json
import statistics as st
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROWS = HERE / "pilot.jsonl"
COND = {"false": "off", "true": "all on",
        "no-seeding,no-ebsd,no-noise,no-queue": "failures only", "no-failures,no-ebsd,no-noise,no-queue": "seeding only",
        "no-failures,no-seeding,no-ebsd,no-queue": "noise only", "no-failures,no-seeding,no-ebsd,no-noise": "queue only"}
CAMPS = ("flaime_al", "onr_cu")
CN = {"flaime_al": "Al", "onr_cu": "Cu"}
LN = {"vertical": "automated", "conventional": "conventional"}


def med(v):
    v = [x for x in v if x is not None]
    return None if not v else st.median(v)


def fmt(x, nd=0):
    return "-" if x is None else (f"{x:,.{nd}f}")


def main():
    rows = [json.loads(l) for l in ROWS.read_text().splitlines() if l.strip()]
    by = {}
    for r in rows:
        by.setdefault((r["lab"], r["stock"], COND[r["dec4"]]), {})[r["seed"]] = r
    out = dict(what=__doc__.split("\n\n")[0], n_rows=len(rows), arms={}, time_factor={})
    L = ["# Round 6b's Dec 4 pilot: what each note changes (heuristic and funnel, HPC scale 1)", "",
         __doc__.split("\n\n", 2)[2].strip().replace("\n", " "), "",
         "Medians over the seeds named. T1/T2: the first day the campaign's best new alloy reached the target "
         "(`>365`: not in the year; the count is the seeds that reached it). Spent: the campaign's own money "
         "(stock, consumables, partners and services) over the year. Lots: powder lots made. CPU: seconds a run.", ""]
    L.append("| Lab | Stock | Notes | Seeds | Al best | Al T1 day (seeds) | Cu best | Cu T1 day (seeds) | Al new alloys "
             "| Cu new alloys | Al lots | Cu lots | Al spent | Cu spent | CPU s |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    ratios = {}
    for (lab, stock, cond), d in sorted(by.items(), key=lambda kv: (kv[0][0] != "vertical", kv[0][1],
                                                                       list(COND.values()).index(kv[0][2]))):
        seeds = sorted(d)
        rec = dict(seeds=seeds, cpu=med([d[s]["cpu"] for s in seeds]))
        cells = []
        for k in CAMPS:
            cs = [d[s]["campaigns"][k] for s in seeds]
            t2 = [c["to_T"].get("T2") for c in cs]
            t1 = [c["to_T"].get("T1") for c in cs]
            spent = [c["per_alloy"]["direct_total_usd"] for c in cs]
            rec[k] = dict(best_new=med([c["best_new"] for c in cs]), t1_day=med(t1), t1_seeds=sum(x is not None for x in t1),
                          t2_day=med([x if x is not None else 9999 for x in t2]), t2_seeds=sum(x is not None for x in t2),
                          n_new=med([c["n_new_alloys"] for c in cs]), spent=med(spent), n_lots=med([c["n_lots"] for c in cs]))
        out["arms"][f"{lab}|{stock}|{cond}"] = rec
        a, c = rec["flaime_al"], rec["onr_cu"]
        t1s = lambda x: (">365" if x["t1_seeds"] == 0 else fmt(x["t1_day"])) + f" ({x['t1_seeds']})"
        L.append(f"| {LN[lab]} | {stock} | {cond} | {','.join(map(str, seeds))} | {fmt(a['best_new'], 3)} | {t1s(a)} | "
                 f"{fmt(c['best_new'], 3)} | {t1s(c)} | {fmt(a['n_new'])} | {fmt(c['n_new'])} | {fmt(a['n_lots'])} | "
                 f"{fmt(c['n_lots'])} | ${fmt(a['spent'])} | ${fmt(c['spent'])} | {fmt(rec['cpu'])} |")
        if cond == "all on":
            off = by.get((lab, stock, "off"), {})
            for s in seeds:
                if s in off and off[s]["cpu"] > 0:
                    ratios.setdefault(lab, []).append(d[s]["cpu"] / off[s]["cpu"])
    # what the switches did, in each run with them all on
    L += ["", "**What the switches did** (each run with all five on): the literature searches' ends (day), the "
          "atomizer's failed runs, redos and stopped lots, the jobs the failure floor redid, the actions the queue "
          "rule turned away, and the bookings that start after the year.", "",
          "| Lab | Stock | Seed | Search ends Al / Cu | Atomizer failed Al / Cu | Redos | Lots stopped | Floor redos "
          "| Queue: turned away | Bookings past the end |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: (r["lab"] != "vertical", r["stock"], r["seed"])):
        if COND[r["dec4"]] != "all on":
            continue
        d = r["dec4_report"] or {}
        sd, fa, q = d.get("seeding", {}), (d.get("failures") or {}).get("atomizer", {}), d.get("queue") or {}
        g = lambda k, f: fa.get(k, {}).get(f, 0)
        L.append(f"| {LN[r['lab']]} | {r['stock']} | {r['seed']} | "
                 f"{sd.get('flaime_al', {}).get('until_d', '-')} / {sd.get('onr_cu', {}).get('until_d', '-')} | "
                 f"{g('flaime_al', 'failed')} / {g('onr_cu', 'failed')} | "
                 f"{g('flaime_al', 'redos') + g('onr_cu', 'redos')} | "
                 f"{g('flaime_al', 'lots_stopped') + g('onr_cu', 'lots_stopped')} | "
                 f"{(d.get('failures') or {}).get('floor_redos_total', 0)} | "
                 f"{sum(sum(v.values()) for v in (q.get('refused') or {}).values()):,} | "
                 f"{sum((q.get('bookings_past_horizon') or {}).values()):,} |")
    out["time_factor"] = {"fast": {lab: round(st.median(v), 3) for lab, v in ratios.items()}}
    out["time_factor_note"] = ("CPU seconds with all five switches over the same run's without, median over the "
                               "paired one-year runs, heuristic and funnel at HPC scale 1; bench6.timings applies it to "
                               "a run's work less the HPC stream (which the notes don't change). BOFN and pKGFN not "
                               "measured on two-year runs: taken as 1")
    L += ["", "**Run time.** CPU seconds with all five switches over the same run without them (paired by seed): " +
          ", ".join(f"{LN[lab]} lab {st.median(v):.2f} (n={len(v)})" for lab, v in sorted(ratios.items())) + ".", ""]
    (HERE / "dec4_pilot.json").write_text(json.dumps(out, indent=1) + "\n")
    (HERE / "dec4_pilot.md").write_text("\n".join(L) + "\n")
    tf = dict(time_factor=out["time_factor"], note=out["time_factor_note"],
              source="out/twin6/checks/dec4_pilot/ (summarize.py)")
    (HERE.parent / "dec4_pilot.json").write_text(json.dumps(tf, indent=1) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
