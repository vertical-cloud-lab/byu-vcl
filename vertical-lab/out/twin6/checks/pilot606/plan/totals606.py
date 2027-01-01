"""PR 606's benchmark plan: CPU-hours per method, lab and horizon, and the totals of each stage, for the recommended
version and a cheaper one. Reads ``cost_plan606.json`` (the pilot's arms: year 1 measured, later years projected by
``cost_plan606.py``); the methods the pilot did not run are priced from the stated basis below, and marked so.

    python out/twin6/checks/pilot606/plan/totals606.py      # -> totals606.json, costs606.md

Where a run goes: a hosted GitHub runner if it needs at most 20 CPU-h and no simulated day over 1 CPU-h (up to four
chained 5-hour jobs; the pilot chained up to 15 for its slowest runs, which works but is slow to shepherd); otherwise
BYU's ORC, where a run is one batch job. Before stage 0 a day over about 5 CPU-h couldn't run on hosted runners at
all, since a job stopped only at a day's boundary; stage 0's job script saves inside a day (``inday=1``), so such runs
are now only slow to shepherd there, not impossible, and the rule is kept as a matter of shepherding.

**Changed on 2026-12-31, after the pilot** (``reach/target606.md``): the recommended and cheaper versions add stage
2c, 16 more automated-lab seeds (32 in all) of the four methods in the main comparisons 1, 3, 5 and 7 (standard BO,
BOFN with reuse, the researcher-led campaign and feasible-only random), for days and dollars to T90. The top-up of the
conventional lab's comparisons 2, 4 and 6 to 32 seeds at year 5 is priced apart (``TOPUP``), since it runs only if
stage 3's first seeds call for it. Everything is simulated.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
YEARS = (1, 2, 3, 5)
LABS = ("vertical", "conventional")
LAB = {"vertical": "automated", "conventional": "conventional"}

# Methods of the plan: name in the plan, the twin's arm, its role
METHODS = [
    ("uniform random", "random_uniform", "baseline"),
    ("feasible-only random", "random_filtered", "baseline"),
    ("tiered CALPHAD screening", "tiered", "baseline"),
    ("researcher-led campaign", "expert", "baseline"),
    ("standard BO", "gpbo7", "primary"),
    ("standard BO, calibrated (fully Bayesian porosity)", "gpbo7_cal", "ablation"),
    ("standard BO, score only", "gpbo7_score", "ablation"),
    ("standard BO, EI", "gpbo7_ei", "ablation"),
    ("SAASBO", "saasbo7", "method"),
    ("BOFN with powder reuse", "bofn7", "method"),
    ("BOFN without powder reuse", "bofn7_noreuse", "ablation"),
    ("pKGFN (the twin's own, network KG)", "pkgfn3_ga", "stand-in"),
    ("pKGFN (the authors' partial_kgfn)", "pkgfn_authors", "method"),
]

# Not in the pilot: priced from another arm, or from an earlier measurement
EST = {
    "tiered": dict(of="random_uniform", factor=1.5,
                   why="no models: one 256-design open-CALPHAD screen, then a fixed list (twin/policies.py `Tiered`); "
                       "random search's CPU x1.5"),
    "expert": dict(per_year_h=0.16,
                   why="round 6g's two-year pilots of `expert` (r6g/cost6g.json: 0.18-0.32 CPU-h for 730 days, both "
                       "labs), scaled by days"),
    "bofn7_noreuse": dict(of="bofn7", factor=1.0,
                          why="`bofn7` with `REUSE` off (twin/opt/bofn7.py): the same models and search, so `bofn7`'s "
                              "CPU"),
    "pkgfn3_ga": dict(of="bofn7", factor={"vertical": 1.5, "conventional": 1.2},
                      why="round 6f's think6 laws (r6f/cost6f.md) put the twin's pKGFN at 1.4-1.5x BOFN in the "
                          "automated lab; round 6g's conventional pilots at about 1.2x"),
    "saasbo7@vertical": dict(of="gpbo7_cal", factor=2.0,
                             why="not run in the automated lab: in the conventional lab a `saasbo7` decision costs "
                                 "1.9-2.1x a `gpbo7_cal` one at the same data (n 30-120), as it refits all four "
                                 "models by NUTS"),
    "pkgfn_authors": dict(per_decision_s=326.0, exponent=1.63,
                          why="digital-alloy-lab PR 656: the authors' code took about 326 CPU s a step on the MS&T "
                              "problem (data n about 50) with its search cut to 2 restarts and 16 raw samples (at "
                              "the authors' own settings at least 10x more); grown with the data as a `bofn7` "
                              "decision does (n^1.63), at the twin's decision rates"),
}
DEC_PER_DAY = {"vertical": 1.57, "conventional": 0.38}   # aluminum + copper decisions a day at year end (pilot)


def load():
    return json.loads((HERE / "cost_plan606.json").read_text())


def tests_at(C, lab, Y):
    """Mean aluminum tests at the end of year Y across the pilot's GP arms (for the authors' pKGFN price)."""
    xs = [v[f"y{Y}_tests"] for k, v in C["arms"].items() if k.startswith(lab + "|") and k.split("|")[1] in
          ("gpbo7", "gpbo7_cal", "bofn7")]
    return sum(xs) / len(xs)


def cost(C, lab, arm, Y):
    """(CPU-h a run, CPU-h a run at the high end, the day's peak CPU-h, basis)."""
    key = f"{lab}|{arm}"
    if key in C["arms"]:
        v = C["arms"][key]
        basis = "measured" if Y == 1 else ("projected" + (f", exponent of `{v['borrowed']}`" if v.get("borrowed")
                                                          else ""))
        return v[f"y{Y}_h"], v[f"y{Y}_h_hi"], v[f"y{Y}_peak_day_h"], basis
    e = EST.get(f"{arm}@{lab}") or EST.get(arm)
    if e is None:
        return None
    if "of" in e:
        f = e["factor"][lab] if isinstance(e["factor"], dict) else e["factor"]
        m, hi, pk, _ = cost(C, lab, e["of"], Y)
        return m * f, hi * f, pk * f, f"estimated: {e['of']} x{f}"
    if "per_year_h" in e:
        return e["per_year_h"] * Y, e["per_year_h"] * Y * 2, 0.001, "estimated: round 6g"
    if "per_decision_s" in e:
        # decisions at the lab's rate, each 326 s at n = 50, growing as (n / 50)^1.63; n grows linearly from 0
        tot, peak = 0.0, 0.0
        n_end = tests_at(C, lab, Y)
        days = 365 * Y
        for d in range(1, days + 1):
            n = max(n_end * d / days, 50.0)
            s = DEC_PER_DAY[lab] * e["per_decision_s"] * (n / 50.0) ** e["exponent"]
            tot += s
            peak = s
        return tot / 3600, tot / 3600 * 10, peak / 3600, "estimated: PR 656's step time, grown with the data"
    return None


def where(h, peak):
    if h <= 20 and peak <= 1.0:
        return "hosted"
    return "ORC"


# Changed on 2026-12-31 (reach/target606.md): the four methods in comparisons 1, 3, 5 and 7 at 32 seeds in the automated
# lab's year 1, for days and dollars to T90
MAIN4 = ("gpbo7", "bofn7", "expert", "random_filtered")
STAGE_2C = dict(stage="2c. twin, automated lab's year 1 at 16 more seeds for the four methods in comparisons 1, 3, 5 "
                      "and 7 (32 in all; changed 2026-12-31)",
                runs=[("vertical", a, 1) for a in MAIN4], seeds=16)
# Priced apart: seeds 16-31 of the conventional lab's comparisons 2, 4 and 6 to year 5, only if stage 3's first 16
# seeds call for it (reach/target606.md)
TOPUP = dict(stage="3c (if needed). conventional lab, seeds 16-31 of standard BO, BOFN, the researchers and "
                   "feasible-only random from year 1 to year 5",
             runs=[("conventional", a, 5) for a in MAIN4], from_year=1, seeds=16)


# The plan's stages: (name, level, what runs). Twin runs carry on from the previous stage's day-365 checkpoints, so a
# longer horizon costs only its extra years.
def stages(version):
    S = []
    twin = [m[1] for m in METHODS if m[1] != "pkgfn_authors"]
    ablations = ("gpbo7_cal", "gpbo7_score", "gpbo7_ei", "bofn7_noreuse")
    main5 = [a for a in twin if a not in ablations]
    core = ["random_uniform", "random_filtered", "tiered", "expert", "gpbo7", "saasbo7", "bofn7"]
    if version == "recommended":
        S.append(dict(stage="2. twin, year 1, both labs (the authors' pKGFN in the conventional lab only)",
                      runs=[(lab, a, 1) for lab in LABS for a in twin] + [("conventional", "pkgfn_authors", 1)]))
        S.append(dict(stage="2b. twin, conventional lab's year 1 at 16 more seeds (32 in all; seeds606.py)",
                      runs=[("conventional", a, 1) for a in twin] + [("conventional", "pkgfn_authors", 1)],
                      seeds=16))
        S.append(STAGE_2C)
        S.append(dict(stage="3a. twin, conventional lab to year 5 (every method but the ablations)",
                      runs=[("conventional", a, 5) for a in main5], from_year=1))
        S.append(dict(stage="3b. twin, conventional lab's ablations to year 3",
                      runs=[("conventional", a, 3) for a in ablations], from_year=1))
        S.append(dict(stage="4. twin, automated lab to year 2 (the planners that can)",
                      runs=[("vertical", a, 2) for a in ("random_uniform", "random_filtered", "tiered", "expert",
                                                         "gpbo7", "gpbo7_score", "gpbo7_ei")], from_year=1))
        S.append(dict(stage="5. twin, screen right and wrong (year 1 automated, year 5 conventional)",
                      runs=[(lab, a, 1 if lab == "vertical" else 5) for lab in LABS
                            for a in ("random_uniform", "tiered", "expert", "gpbo7")], cases=2))
    else:
        S.append(dict(stage="2. twin, year 1, both labs (core methods)",
                      runs=[(lab, a, 1) for lab in LABS for a in core]))
        S.append(dict(stage="2b. twin, conventional lab's year 1 at 16 more seeds (core methods; 32 in all)",
                      runs=[("conventional", a, 1) for a in core], seeds=16))
        S.append(STAGE_2C)
        S.append(dict(stage="3. twin, conventional lab to year 3 (core methods)",
                      runs=[("conventional", a, 3) for a in core], from_year=1))
    return S


def main():
    C = load()
    rows = []
    for name, arm, role in METHODS:
        for lab in LABS:
            r = dict(method=name, arm=arm, role=role, lab=lab)
            for Y in YEARS:
                c = cost(C, lab, arm, Y)
                r[f"y{Y}"] = None if c is None else dict(h=c[0], hi=c[1], peak=c[2], basis=c[3],
                                                         where=where(c[0], c[2]))
            rows.append(r)
    out = dict(rows=rows, versions={})

    def price(st, seeds):
        hosted = orc = 0.0
        for lab, arm, Y in st["runs"]:
            c = cost(C, lab, arm, Y)
            prev = cost(C, lab, arm, st["from_year"]) if st.get("from_year") else None
            h = c[0] - (prev[0] if prev else 0.0)
            h *= st.get("seeds", seeds) * st.get("cases", 1)
            if where(c[0], c[2]) == "hosted":
                hosted += h
            else:
                orc += h
        return dict(stage=st["stage"], hosted=hosted, orc=orc, n_runs=len(st["runs"]) *
                    st.get("seeds", seeds) * st.get("cases", 1))

    for version, seeds in (("recommended", 16), ("cheaper", 16)):
        V = [price(st, seeds) for st in stages(version)]
        out["versions"][version] = dict(seeds=seeds, stages=V)
    out["topup"] = price(TOPUP, 16)
    (HERE / "totals606.json").write_text(json.dumps(out, indent=1))
    md = ["# PR 606: what the full benchmark costs (generated by `totals606.py`)", "",
          "> **Re-priced on 2026-12-31 from stage 0's measured CPU:** year 1 of every method, and so stage 2, is now "
          "priced in [`costs_s0.md`](costs_s0.md) (`reprice_s0.py`), which supersedes the year-1 column and the "
          "stage-2 rows below. Later years and stages 3 to 5 are still the pilot's projections here.", "",
          "CPU-hours a run (mean over the pilot's seeds; the high end of the exponent's 90 % interval in brackets for "
          "projections), with where a run that long would go. Year 1 is the pilot's measurement where the pilot ran "
          "the arm; later years are projected (`cost_plan606.py`); a method the pilot didn't run is estimated from "
          "the basis given. Every run holds both alloys' campaigns. Everything is simulated.", "",
          "| Method | Role | Lab | 1 year | 2 years | 3 years | 5 years | Largest day at 5 years, CPU-h | Basis |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        cells = []
        for Y in YEARS:
            c = r[f"y{Y}"]
            if c is None:
                cells.append("–")
            elif Y == 1 and c["basis"] == "measured":
                cells.append(f"{c['h']:.1f} ({c['where']})")
            else:
                cells.append(f"{c['h']:,.1f} [{c['hi']:,.0f}] ({c['where']})" if c["h"] < 100 else
                             f"{c['h']:,.0f} [{c['hi']:,.0f}] ({c['where']})")
        c5 = r["y5"]
        basis = c5["basis"] if c5 else "–"
        e = EST.get(f"{r['arm']}@{r['lab']}") or EST.get(r["arm"])
        why = "; " + e["why"] if (e and basis.startswith("estimated")) else ""
        md.append(f"| {r['method']} (`{r['arm']}`) | {r['role']} | {LAB[r['lab']]} | " + " | ".join(cells) +
                  f" | {c5['peak']:.2f} | {basis}{why} |")
    for version, V in out["versions"].items():
        md += ["", f"**{version.capitalize()} version, {V['seeds']} seeds: CPU-hours by stage**", "",
               "| Stage | Runs | Hosted runners | ORC | Total |", "|---|---|---|---|---|"]
        th = to = 0.0
        for s in V["stages"]:
            md.append(f"| {s['stage']} | {s['n_runs']} | {s['hosted']:,.0f} | {s['orc']:,.0f} | "
                      f"{s['hosted'] + s['orc']:,.0f} |")
            th += s["hosted"]
            to += s["orc"]
        md.append(f"| **all twin stages** | | **{th:,.0f}** | **{to:,.0f}** | **{th + to:,.0f}** |")
    t = out["topup"]
    md += ["", "**Priced apart, only if stage 3's first seeds call for it** (changed on 2026-12-31):", "",
           "| Stage | Runs | Hosted runners | ORC | Total |", "|---|---|---|---|---|",
           f"| {t['stage']} | {t['n_runs']} | {t['hosted']:,.0f} | {t['orc']:,.0f} | {t['hosted'] + t['orc']:,.0f} |"]
    (HERE / "costs606.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
