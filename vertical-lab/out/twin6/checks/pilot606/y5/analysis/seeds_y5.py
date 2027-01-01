"""PR 606, five years: the caps for misses at each readout, what 32 seeds can detect there, and what 48 or 64 seeds
would buy for BOFN against standard BO. Read only; no twin is run.

    cd vertical-lab
    python out/twin6/checks/pilot606/y5/analysis/seeds_y5.py     # -> seeds_y5.json, seeds_y5.md (under a minute)

Written on 2027-01-01, after the pilot and stage 0 were seen and before any five-year run existed, as part of
``analysis_y5.md`` (this folder). Everything is simulated.

**Inputs, all from year 1.** No run of PR 606's planners goes past day 365 yet.

* The pilot's 120 runs (8 seeds; the old noise handling; the random searches without aluminum's mineral-burden cap):
  each run's restricted days and dollars to T90 and T95 at day 365 (``../../plan/reach/target606.json``: misses score
  365 days and the lab's year-1 cap), and B and R under part 2's rule (``../../plan/seeds606.py``'s ``values``).
* Stage 0's year-1 runs with the new noise handling (``../../stage0/paired_s0.json``, ``noise=fixed``, day 365): days
  and dollars to T90, B and R. A check on the pilot's spreads, with fewer seeds (8 conventional, 4 automated).
* ``history_y5.json`` (this folder, ``history_y5.py``): the largest spend rate in the last quarter of year 1 among
  each lab's pilot runs (the caps), and the older five-year grid's paired spreads at days 365, 730, 1,096 and 1,826.

**Caps** (analysis_y5.md, section 3). cap(H) = year 1's cap + r x (H - 365) / 365, rounded up to the next $0.1M, where
r is the largest annualized direct spend over the last quarter of year 1 (days 273.75 to 365) among all of the lab's
pilot runs, every method pooled. Day 365 keeps year 1's caps exactly.

**Spreads past year 1 are assumed**, two ways, since no five-year run exists:

* (a) *as in year 1*: the paired sd at the readout is year 1's. Right if the runs that missed by day 365 reach soon
  after it, or never reach in either method of a pair.
* (b) *as in the older grid*: for days and dollars, the grid's paired sd at that readout as a share of the horizon
  (days) or of its cap (dollars), times PR 606's horizon or cap. The grid's pairs had about half their runs still
  short of the target at day 1,826, the worst case for a restricted mean. For B, year 1's sd times the grid's ratio of
  B's sd at the readout to its sd at day 365 (B's spread shrank there). R keeps year 1's sd in both (the grid has no
  recommendation rule). The grid's within-5 % target (about T91 here) stands in for T90, and for T95 in the automated
  lab and lab against lab, where no grid run came within 2 %; its within-2 % target (about T94) stands in for T95 in
  the conventional lab.

**Detectable**: ``analyze606.detectable``, the smallest paired difference a two-sided paired t-test detects with 80 %
power, at the level of the test's family: 10 %/13 (0.77 %) for year 1's family of 13, which the conventional lab's
six tests at day 1,826 complete (``../../stage2/analysis_s2.md``); 10 %/7 (1.43 %) for the new year-5 family of 7 and
for each companion family of 7; 10 % (plain 90 % intervals) for the readouts at years 2 and 3. Equivalence margins:
``target606.tost_margin``'s formula (two one-sided tests at 5 %, i.e. a 90 % interval inside the margin, with 80 %
power when the true difference is 0).

The truth is read only for scoring (each test's true utility, as the rows and the earlier scripts store it)."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
PILOT = HERE.parents[1]                                   # out/twin6/checks/pilot606
sys.path.insert(0, str(PILOT / "results"))
sys.path.insert(0, str(PILOT / "plan"))
import analyze606 as A                                    # noqa: E402
import seeds606 as S6                                     # noqa: E402

FW = 0.10
A13, A7, A90 = FW / 13, FW / 7, FW                        # year 1's family of 13; a family of 7; a plain 90 % interval
HZ = (365, 730, 1096, 1826)
SEEDS = (32, 48, 64)
LAB_NAME = {"vertical": "automated", "conventional": "conventional"}
CAMPS = ("flaime_al", "onr_cu")
POOL = {"vertical": ("bofn7", "gpbo7", "gpbo7_cal", "gpbo7_ei", "gpbo7_score", "random_filtered"),
        "conventional": ("bofn7", "gpbo7", "gpbo7_cal", "gpbo7_ei", "gpbo7_score", "random_filtered", "saasbo7")}
MEAS = ("T90 days", "T90 $", "T95 days", "T95 $", "B", "R")


def ceil01(x):
    return math.ceil(x / 1e5 - 1e-9) * 1e5


def detect(sd, n, alpha):
    if sd is None or not np.isfinite(sd) or sd <= 0:
        return None                                    # no spread to go on (in year 1 every run of both missed)
    return float(A.detectable(sd, n, alpha=alpha))


def tost(sd, n, alpha=0.05, power=0.8):
    """``target606.tost_margin``: the margin a paired TOST establishes with ``power`` when the true difference is 0."""
    if not sd or sd <= 0:
        return None
    df = n - 1
    return float((stats.t.ppf(1 - alpha, df) + stats.t.ppf(1 - (1 - power) / 2, df)) * sd / math.sqrt(n))


# ------------------------------------------------------------------------------------------------- caps
def caps(hist):
    P = hist["pilot"]["summary"]
    y1 = json.loads((PILOT / "plan" / "reach" / "target606.json").read_text())["caps"]
    out = {}
    for camp in CAMPS:
        for lab in ("vertical", "conventional"):
            s = P[f"{lab}|{camp}"]
            r = s["rate_q4_max"]
            c = {365: float(y1[camp][lab])}
            for H in HZ[1:]:
                c[H] = ceil01(c[365] + r * (H - 365) / 365.0)
            alt = dict(
                last_half=dict(rate=s["rate_h2_max"], caps={H: ceil01(c[365] + s["rate_h2_max"] * (H - 365) / 365.0)
                                                           for H in HZ[1:]}),
                proportional={H: ceil01(c[365] * H / 365.0) for H in HZ[1:]})
            out[f"{lab}|{camp}"] = dict(rate_q4_max=r, spend_365_max=s["spend_365_max"],
                                        spend_365_max_run=s["spend_365_max_run"], caps=c, not_chosen=alt)
    return out


# ------------------------------------------------------------------------------------------------- year 1's values
def pilot_values():
    """{measure: {(lab, arm, seed): value}}: restricted days and dollars to T90 and T95 at day 365 (misses: 365 days,
    the lab's year-1 cap; lab against lab: ``usd_s_both``, the automated lab's cap), B and R (part 2's rule)."""
    t = json.loads((PILOT / "plan" / "reach" / "target606.json").read_text())
    v = {m: {} for m in MEAS}
    v.update({"T90 $ both": {}, "T95 $ both": {}})
    for name, r in t["runs"].items():
        lab, rest = name.split("_", 1)
        arm, s = rest.rsplit("_s", 1)
        k = (lab, arm, int(s))
        for T in ("T90", "T95"):
            v[f"{T} days"][k] = float(r[T]["days_s"])
            v[f"{T} $"][k] = float(r[T]["usd_s"])
            v[f"{T} $ both"][k] = float(r[T]["usd_s_both"])
    reach = {name: {T: bool(r[T]["reached"]) for T in ("T90", "T95")} for name, r in t["runs"].items()}
    br = S6.values()
    v["B"] = dict(br["B"])
    v["R"] = dict(br["R, part 2's rule"])
    return v, reach, t


def stage0_values():
    """Stage 0's year-1 runs with the new noise handling (``noise=fixed``, day 365): T90 days and dollars, B, R."""
    p = json.loads((PILOT / "stage0" / "paired_s0.json").read_text())
    v = {m: {} for m in ("T90 days", "T90 $", "B", "R")}
    for r in p["runs"]:
        if r["variant"] != "fixed" or int(r["day"]) != 365 or r.get("hz") or r.get("screen") not in (None, "pilot"):
            continue
        k = (r["lab"], r["arm"], int(r["seed"]))
        v["T90 days"][k], v["T90 $"][k], v["B"][k], v["R"][k] = r["days"], r["usd"], r["B"], r["R"]
    return v


def pair(v, la, a, lb, b):
    seeds = sorted({s for (l, x, s) in v if (l, x) == (la, a)} & {s for (l, x, s) in v if (l, x) == (lb, b)})
    d = [v[(la, a, s)] - v[(lb, b, s)] for s in seeds]
    if len(d) < 3:
        return None
    return dict(sd=float(np.std(d, ddof=1)), mean=float(np.mean(d)), n=len(d))


def pooled(v, lab, arms):
    sds = []
    for i, a in enumerate(arms):
        for b in arms[i + 1:]:
            p = pair(v, lab, a, lab, b)
            if p:
                sds.append(p["sd"])
    if not sds:
        return None
    return dict(sd=float(np.sqrt(np.mean(np.square(sds)))), pairs=len(sds))


# the groups: (label, how year 1's spread is taken, the grid group, the lab whose cap scores misses)
GROUPS = {
    "automated, any two methods": (("pool", "vertical"), "automated", "vertical"),
    "automated, bofn7 - gpbo7 (comparison 1)": (("pair", "vertical", "bofn7", "vertical", "gpbo7"), "automated",
                                                "vertical"),
    "automated, gpbo7 - random_filtered (comparison 5)": (("pair", "vertical", "gpbo7", "vertical", "random_filtered"),
                                                          "automated", "vertical"),
    "conventional, any two methods": (("pool", "conventional"), "conventional", "conventional"),
    "conventional, bofn7 - gpbo7 (comparison 2)": (("pair", "conventional", "bofn7", "conventional", "gpbo7"),
                                                   "conventional", "conventional"),
    "conventional, gpbo7 - random_filtered (comparison 6)": (("pair", "conventional", "gpbo7", "conventional",
                                                              "random_filtered"), "conventional", "conventional"),
    "lab against lab (comparison 7; stand-in: gpbo7 in both labs)": (("pair", "vertical", "gpbo7", "conventional",
                                                                      "gpbo7"), "lab against lab", "vertical"),
}
GRID_TARGET = {"automated": {"T90": "W5", "T95": "W5"}, "lab against lab": {"T90": "W5", "T95": "W5"},
               "conventional": {"T90": "W5", "T95": "W2"}}


def year1_sd(v, how, meas):
    vv = v[meas] if not (how[0] == "pair" and how[1] != how[3] and meas.endswith("$")) else v[meas + " both"]
    if how[0] == "pool":
        p = pooled(vv, how[1], POOL[how[1]])
        return None if p is None else dict(sd=p["sd"], n=8, pairs=p["pairs"], mean=None)
    p = pair(vv, how[1], how[2], how[3], how[4])
    return None if p is None else dict(sd=p["sd"], n=p["n"], pairs=1, mean=p["mean"])


def stage0_sd(v0, how, meas):
    if meas not in v0:
        return None
    if how[0] == "pool":
        arms = sorted({a for (l, a, s) in v0[meas] if l == how[1] and a in POOL[how[1]]})
        p = pooled(v0[meas], how[1], arms)
        return None if p is None else dict(sd=p["sd"], pairs=p["pairs"], arms=arms)
    if how[1] != how[3]:
        return None                                    # stage 0 has no conventional gpbo7 paired with automated gpbo7
    p = pair(v0[meas], how[1], how[2], how[3], how[4])
    return None if p is None else dict(sd=p["sd"], n=p["n"], mean=p["mean"])


def sd_at(sd1, meas, H, grid_group, cap_lab, camp_caps, G):
    """(a) and (b) at readout H (see the docstring)."""
    if sd1 is None:
        return None, None
    if H == 365:
        return sd1, sd1
    gs = G["spreads"][grid_group]
    g_at, g_365 = gs[str(H)], gs["365"]
    if meas in ("B",):
        r = g_at["sd"]["B"] / g_365["sd"]["B"] if g_365["sd"]["B"] > 0 else 1.0
        return sd1, sd1 * r
    if meas == "R":
        return sd1, sd1
    T, unit = meas.split()
    tag = GRID_TARGET[grid_group][T]
    if unit == "days":
        return sd1, g_at["sd"][f"days_{tag}"] / H * H
    grid_cap = g_at["caps"]["vertical" if grid_group != "conventional" else "conventional"]
    return sd1, g_at["sd"][f"usd_{tag}"] / grid_cap * camp_caps[f"{cap_lab}|flaime_al"]["caps"][H]


# ------------------------------------------------------------------------------------------------- the tests
# the primary tests at each horizon (analysis_y5.md section 2), with the group whose spread sets their power
PRIMARY = [
    # (readout, family, comparison, measure, group, level)
    (365, "year 1's 13 (analysis_s2.md)", "1 bofn7 - gpbo7", "T90 days", "automated, bofn7 - gpbo7 (comparison 1)", A13),
    (365, "year 1's 13 (analysis_s2.md)", "1 bofn7 - gpbo7", "T90 $", "automated, bofn7 - gpbo7 (comparison 1)", A13),
    (365, "year 1's 13 (analysis_s2.md)", "3 gpbo7 - expert", "T90 days", "automated, any two methods", A13),
    (365, "year 1's 13 (analysis_s2.md)", "3 gpbo7 - expert", "T90 $", "automated, any two methods", A13),
    (365, "year 1's 13 (analysis_s2.md)", "5 gpbo7 - random_filtered", "T90 days",
     "automated, gpbo7 - random_filtered (comparison 5)", A13),
    (365, "year 1's 13 (analysis_s2.md)", "5 gpbo7 - random_filtered", "T90 $",
     "automated, gpbo7 - random_filtered (comparison 5)", A13),
    (365, "year 1's 13 (analysis_s2.md)", "7 automated gpbo7 - conventional expert", "T90 days",
     "lab against lab (comparison 7; stand-in: gpbo7 in both labs)", A13),
    (1826, "year 1's 13, completed", "2 bofn7 - gpbo7", "T90 days", "conventional, bofn7 - gpbo7 (comparison 2)", A13),
    (1826, "year 1's 13, completed", "2 bofn7 - gpbo7", "T90 $", "conventional, bofn7 - gpbo7 (comparison 2)", A13),
    (1826, "year 1's 13, completed", "4 gpbo7 - expert", "T90 days", "conventional, any two methods", A13),
    (1826, "year 1's 13, completed", "4 gpbo7 - expert", "T90 $", "conventional, any two methods", A13),
    (1826, "year 1's 13, completed", "6 gpbo7 - random_filtered", "T90 days",
     "conventional, gpbo7 - random_filtered (comparison 6)", A13),
    (1826, "year 1's 13, completed", "6 gpbo7 - random_filtered", "T90 $",
     "conventional, gpbo7 - random_filtered (comparison 6)", A13),
    (1826, "year 5's 7 (new)", "1 bofn7 - gpbo7", "T95 days", "automated, bofn7 - gpbo7 (comparison 1)", A7),
    (1826, "year 5's 7 (new)", "1 bofn7 - gpbo7", "T95 $", "automated, bofn7 - gpbo7 (comparison 1)", A7),
    (1826, "year 5's 7 (new)", "3 gpbo7 - expert", "T95 days", "automated, any two methods", A7),
    (1826, "year 5's 7 (new)", "3 gpbo7 - expert", "T95 $", "automated, any two methods", A7),
    (1826, "year 5's 7 (new)", "5 gpbo7 - random_filtered", "T95 days",
     "automated, gpbo7 - random_filtered (comparison 5)", A7),
    (1826, "year 5's 7 (new)", "5 gpbo7 - random_filtered", "T95 $",
     "automated, gpbo7 - random_filtered (comparison 5)", A7),
    (1826, "year 5's 7 (new)", "7 automated gpbo7 - conventional expert", "T90 days",
     "lab against lab (comparison 7; stand-in: gpbo7 in both labs)", A7),
]
FULL = ("automated, any two methods", "automated, bofn7 - gpbo7 (comparison 1)", "conventional, any two methods",
        "conventional, bofn7 - gpbo7 (comparison 2)", "lab against lab (comparison 7; stand-in: gpbo7 in both labs)")


def level_of(H, g, m):
    """The level a test of measure ``m`` in group ``g`` has at readout ``H`` under analysis_y5.md section 2: the
    primary families' (13: 0.77 %; 7: 1.43 %), the companions' (B and R, 1.43 %), else a plain 90 % interval."""
    lab = g.split(",")[0].split(" ")[0]                       # automated, conventional or lab
    if m in ("B", "R"):
        return A7 if H in (365, 1826) else A90
    if H == 365 and m == "T90 days" and lab in ("automated", "lab"):
        return A13
    if H == 365 and m == "T90 $" and lab == "automated":
        return A13
    if H == 1826 and lab == "conventional" and m.startswith("T90"):
        return A13
    if H == 1826 and lab == "automated" and m.startswith("T95"):
        return A7
    if H == 1826 and lab == "lab" and m == "T90 days":
        return A7
    return A90


def main():
    hist = json.loads((HERE / "history_y5.json").read_text())
    G = hist["grid"]
    C = caps(hist)
    v, reach, t = pilot_values()
    v0 = stage0_values()
    out = dict(note="PR 606 five years: caps, detectable differences and BOFN's extra seeds; fixed before any five-year "
                    "run (analysis_y5.md). Simulated.",
               levels=dict(year1_family_13=A13, family_7=A7, readout_90=A90), caps=C, year1={}, primary=[],
               full=[], bofn={})
    # year 1's spreads (pilot and stage 0)
    for g, (how, gg, cl) in GROUPS.items():
        out["year1"][g] = {m: dict(pilot=year1_sd(v, how, m), stage0=stage0_sd(v0, how, m)) for m in MEAS}

    def row(H, g, m, alpha, n=32):
        how, gg, cl = GROUPS[g]
        s1 = out["year1"][g][m]["pilot"]
        sa, sb = sd_at(None if s1 is None else s1["sd"], m, H, gg, cl, C, G)
        return dict(readout=H, group=g, measure=m, level=alpha, n=n, sd_a=sa, sd_b=sb,
                    detect_a=detect(sa, n, alpha), detect_b=detect(sb, n, alpha))

    for H, fam, cmp_, m, g, alpha in PRIMARY:
        out["primary"].append(dict(row(H, g, m, alpha), family=fam, comparison=cmp_))
    for g in FULL:
        for m in MEAS:
            for H in HZ:
                out["full"].append(row(H, g, m, level_of(H, g, m)))
    # BOFN against standard BO at 32, 48 and 64 seeds, both labs
    bofn_rows = {
        "automated, bofn7 - gpbo7 (comparison 1)": ((365, "T90 days", A13), (365, "T90 $", A13), (365, "B", A7),
                                                    (365, "R", A7), (1826, "T95 days", A7), (1826, "T95 $", A7),
                                                    (1826, "B", A7), (1826, "R", A7)),
        "conventional, bofn7 - gpbo7 (comparison 2)": ((365, "B", A7), (365, "R", A7), (1826, "T90 days", A13),
                                                       (1826, "T90 $", A13), (1826, "B", A7), (1826, "R", A7))}
    for g, spec in bofn_rows.items():
        how, gg, cl = GROUPS[g]
        B = out["bofn"][g] = []
        for H, m, alpha in spec:
            s1 = out["year1"][g][m]["pilot"]
            sa, sb = sd_at(s1["sd"], m, H, gg, cl, C, G)
            mean = s1["mean"]
            e = dict(readout=H, measure=m, level=alpha, pilot_mean=mean, sd_a=sa, sd_b=sb,
                     detect_a={n: detect(sa, n, alpha) for n in SEEDS}, detect_b={n: detect(sb, n, alpha) for n in SEEDS})
            if m.endswith("days") or m.endswith("$"):
                e["tost_a"] = {n: tost(sa, n) for n in SEEDS}
                e["tost_b"] = {n: tost(sb, n) for n in SEEDS}
            sd1 = s1["sd"]
            e["seeds_for_pilot_mean"] = (A.n_needed(sd1, abs(mean), alpha=alpha, n_max=5000)
                                         if (mean and sd1 and sd1 > 0) else None)
            B.append(e)
    # year 1's reach by the strong automated methods (context for T95)
    rr = {}
    for name, r in reach.items():
        lab, rest = name.split("_", 1)
        arm, s = rest.rsplit("_s", 1)
        x = rr.setdefault(f"{lab}|{arm}", dict(runs=0, T90=0, T95=0))
        x["runs"] += 1
        x["T90"] += r["T90"]
        x["T95"] += r["T95"]
    out["reach_year1"] = rr
    days95 = {}
    for arm in ("bofn7", "gpbo7", "gpbo7_cal"):
        d = [t["runs"][f"vertical_{arm}_s{s}"]["T95"]["day"] for s in range(8)
             if t["runs"].get(f"vertical_{arm}_s{s}", {}).get("T95", {}).get("reached")]
        d90 = [t["runs"][f"vertical_{arm}_s{s}"]["T90"]["day"] for s in range(8)
               if t["runs"].get(f"vertical_{arm}_s{s}", {}).get("T90", {}).get("reached")]
        days95[arm] = dict(T90_mean_day=float(np.mean(d90)) if d90 else None, T90_n=len(d90),
                           T95_mean_day=float(np.mean(d)) if d else None, T95_n=len(d))
    out["automated_days_among_reachers"] = days95
    (HERE / "seeds_y5.json").write_text(json.dumps(out, indent=1, default=float))
    report(out)


# ------------------------------------------------------------------------------------------------- report
def fmt(m, x):
    if x is None:
        return "–"
    if m.endswith("$"):
        return f"${x / 1e6:.2f}M" if abs(x) >= 1e6 else f"${x / 1e3:,.0f}k"
    if m.endswith("days"):
        return f"{x:,.0f} d"
    return f"{x:.3f}"


def report(o):
    L = ["# PR 606, five years: caps, what the seeds can detect, and BOFN's extra seeds (generated; simulated)", "",
         "Written by [`seeds_y5.py`](seeds_y5.py) on 2027-01-01, after the pilot and stage 0 were seen and before any "
         "five-year run. The rules are in [`analysis_y5.md`](analysis_y5.md); this file holds their numbers. "
         "Everything is simulated.", "",
         "## 1. Caps for misses", "",
         "cap(H) = year 1's cap + r x (H - 365)/365, rounded up to the next $0.1M. r: the largest annualized direct "
         "spend in the last quarter of year 1 among all of the lab's pilot runs, every method pooled "
         "([`history_y5.md`](history_y5.md) section 1). Day 365 keeps year 1's caps.", "",
         "| Lab | Campaign | r, $k a year | Day 365 | Day 730 | Day 1,096 | Day 1,826 | Not chosen: last half-year's "
         "rate (730 / 1,096 / 1,826) | Not chosen: in proportion to the horizon |", "|---|---|---|---|---|---|---|---|---|"]
    for k, c in o["caps"].items():
        lab, camp = k.split("|")
        cc = c["caps"]
        nc = c["not_chosen"]
        L.append(f"| {LAB_NAME[lab]} | {camp} | {c['rate_q4_max'] / 1e3:,.0f} | "
                 + " | ".join(f"${cc[H] / 1e6:.1f}M" for H in HZ) + " | "
                 + " / ".join(f"${nc['last_half']['caps'][H] / 1e6:.1f}M" for H in HZ[1:]) + " | "
                 + " / ".join(f"${nc['proportional'][H] / 1e6:.1f}M" for H in HZ[1:]) + " |")
    L += ["", "Misses score the readout day (730, 1,096 or 1,826) and that cap. Lab against lab scores both labs' "
          "misses at the automated lab's cap, as year 1 does.", "",
          "## 2. Year 1's paired spreads (sd of the seeds' paired differences)", "",
          "Pilot: 8 seeds, the old noise handling, random searches uncapped. Stage 0: the new noise handling, day "
          "365 (8 seeds conventional; 4 automated, and no automated `bofn7` at day 365). Any two methods: root mean "
          "square over every pair of methods but uniform random. Misses: 365 days and the year-1 cap.", "",
          "| Group | " + " | ".join(MEAS) + " |", "|---|" + "---|" * len(MEAS)]
    for g, d in o["year1"].items():
        cells = []
        for m in MEAS:
            p, s = d[m]["pilot"], d[m]["stage0"]
            c = fmt(m, p["sd"]) if p else "–"
            if s:
                c += f" (stage 0: {fmt(m, s['sd'])})"
            cells.append(c)
        L.append(f"| {g} | " + " | ".join(cells) + " |")
    rr = o["reach_year1"]
    L += ["", "Year 1's reach in the pilot (runs reaching T90 / T95 of 8): automated "
          + ", ".join(f"`{k.split('|')[1]}` {v['T90']} / {v['T95']}" for k, v in rr.items() if k.startswith("vertical"))
          + "; conventional " + ", ".join(f"`{k.split('|')[1]}` {v['T90']} / {v['T95']}" for k, v in rr.items()
                                           if k.startswith("conventional")) + ".", ""]
    L += ["## 3. The primary tests and what 32 seeds detect", "",
          "80 % power, two-sided paired t-test at the family's level. (a): the paired sd stays as in year 1. (b): it "
          "grows as in the older grid (about half the runs still short of the target at the readout). At day 365 "
          "the two are the same, year 1's.", "",
          "| Readout | Family | Comparison | Measure | Level | Spread from | sd (a) | Detects (a) | sd (b) | "
          "Detects (b) |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in o["primary"]:
        L.append(f"| {r['readout']:,} | {r['family']} | {r['comparison']} | {r['measure']} | {100 * r['level']:.2f} % | "
                 f"{r['group']} | {fmt(r['measure'], r['sd_a'])} | **{fmt(r['measure'], r['detect_a'])}** | "
                 f"{fmt(r['measure'], r['sd_b'])} | **{fmt(r['measure'], r['detect_b'])}** |")
    L += ["", "## 4. Every lab, readout and measure at 32 seeds", "",
          "The smallest paired difference detected with 80 % power at 32 seeds, (a) / (b), at the level the measure "
          "has at that readout: **0.77 %** (year 1's family of 13), **1.43 %** (the new year-5 family, and the "
          "companions B and R at days 365 and 1,826), otherwise a plain 90 % interval (exploratory; every readout "
          "at days 730 and 1,096). Bold: a primary test. –: year 1 gives no spread (every run of both methods "
          "missed T95 in year 1).", "",
          "| Group | Measure | Day 365 | Day 730 | Day 1,096 | Day 1,826 |", "|---|---|---|---|---|---|"]
    by = {}
    for r in o["full"]:
        by.setdefault((r["group"], r["measure"]), {})[r["readout"]] = r

    def cell(r):
        m = r["measure"]
        a, b = fmt(m, r["detect_a"]), fmt(m, r["detect_b"])
        txt = a if a == b else f"{a} / {b}"
        lv = {A13: "0.77 %", A7: "1.43 %", A90: "90 %"}[r["level"]]
        prim = r["level"] in (A13,) or (r["level"] == A7 and m not in ("B", "R"))
        return (f"**{txt}** ({lv})" if prim else f"{txt} ({lv})")
    for (g, m), d in by.items():
        L.append(f"| {g} | {m} | " + " | ".join(cell(d[H]) for H in HZ) + " |")
    L += ["", "## 5. BOFN against standard BO: what 48 or 64 seeds would buy", "",
          "Detects: the smallest difference found with 80 % power. Equivalence: the margin a 90 % interval falls "
          "inside with 80 % power when the two are truly equal. (a) / (b) as above. Seeds for the pilot's "
          "difference: how many seeds would detect a difference of the size the pilot saw, with 80 % power "
          "(year 1's spread).", "",
          "| Group | Readout | Measure | Level | Pilot's difference (8 seeds) | Detects at 32 / 48 / 64 (a) | "
          "(b) | Equivalence at 32 / 48 / 64 (a) | (b) | Seeds for the pilot's difference |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for g, rows in o["bofn"].items():
        for e in rows:
            m = e["measure"]
            da = " / ".join(fmt(m, e["detect_a"][n]) for n in SEEDS)
            db = " / ".join(fmt(m, e["detect_b"][n]) for n in SEEDS)
            ta = " / ".join(fmt(m, e["tost_a"][n]) for n in SEEDS) if "tost_a" in e else "–"
            tb = " / ".join(fmt(m, e["tost_b"][n]) for n in SEEDS) if "tost_b" in e else "–"
            pm = e["pilot_mean"]
            pm_s = "–" if pm is None else (("+" if pm >= 0 else "−") + fmt(m, abs(pm)))
            sn = e["seeds_for_pilot_mean"]
            L.append(f"| {g} | {e['readout']:,} | {m} | {100 * e['level']:.2f} % | {pm_s} (year 1) | {da} | {db} | "
                     f"{ta} | {tb} | {'–' if sn is None else (f'{sn:,}' if sn < 5000 else 'over 5,000')} |")
    d95 = o["automated_days_among_reachers"]
    L += ["", "The pilot's automated runs that reached, mean day (runs): "
          + "; ".join(f"`{a}` T90 {x['T90_mean_day']:.0f} ({x['T90_n']}), T95 "
                      + (f"{x['T95_mean_day']:.0f} ({x['T95_n']})" if x["T95_mean_day"] else "none")
                      for a, x in d95.items()) + ".", ""]
    (HERE / "seeds_y5.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
