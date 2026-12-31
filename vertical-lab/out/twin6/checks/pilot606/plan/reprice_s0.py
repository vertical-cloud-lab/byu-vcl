"""PR 606: stage 2 re-priced from stage 0's measured CPU (2026-12-31), with ranges and wall times, and the CPU-hours
used so far against the 285 approved.

    cd vertical-lab
    python out/twin6/checks/pilot606/plan/reprice_s0.py      # -> plan/costs_s0.md, plan/costs_s0.json

**Year 1, a run.** Stage 0 ran every arm with the code stage 2 would run (the noise fixes, round 8's engine, the
speed cut, two runs a hosted runner), so its measured CPU is the price where it ran the whole year: the mean over its
seeds of the new noise handling (``noise=fixed``), the range a 90 % t-interval of that mean (one run: half to twice
it). Where stage 0 did not run the whole year the range is a judgment range, given with its reasons below; it is not
an interval. Corrections and gaps:

* ``gpbo7`` and ``gpbo7_score``: stage 0's runs carry the speed cut's fallback (fault 5, stage0/faults/faults_s0.md),
  measured at +16 % in one automated ``gpbo7`` pair on one CPU (``stage0/slow/cutcheck_s0.json``) and applied to both
  labs and both planners; the price and the low end divide by it, the high end does not.
* Automated ``gpbo7_cal``, ``bofn7`` and ``bofn7_noreuse`` ran to day 240 in stage 0, and days 241 to 365 hold 96 to
  97 % of their year's CPU in the pilot. Those days are the pilot's own CPU for them (mean over its seeds,
  ``cpu606.json``) times a ratio. Stage 0's CPU to day 240 was about half the pilot's, for planners with the cut and
  without it (automated ``gpbo7``, no cut: 1.79 against 3.52 CPU-h a year), and that drop is not traced (both
  workflows ran one thread), so nothing says it lasts past day 240. So:
  - ``bofn7`` (no cut): the price uses stage 0's ratio to day 240 (its mean run over the pilot's), the low end its
    lowest run's ratio, and the high end its highest run's, at least 1, the pilot's own late days (the drop does not
    last).
  - ``bofn7_noreuse`` (one run): its own ratio for the price, and ``bofn7``'s range.
  - ``gpbo7_cal`` (the cut saves more as the data grow): the low end is the ratio of the pilot's seed 6's days 358 to
    365 with the cut (0.95 CPU-h) to the other seven seeds' mean for the same days without it (5.54): a ratio across
    seeds, not one seed's. The high end is the cut's own saving measured to day 240 on one CPU (0.57,
    ``cutcheck_s0.json``), with no drop. The price is their geometric mean. The late-day base includes seed 6 (52.8
    CPU-h, the costliest, finished in stage 0 and so missing from ``cpu606.json``): its run's CPU less the other
    seeds' mean to day 240.
* Automated ``saasbo7`` never ran in the automated lab: the plan's basis, 2.0 times ``gpbo7_cal`` (a NUTS refit of all
  four models), low end 1.6 times (stage 0's conventional ratio of the two).
* ``pkgfn3_ga``: stage 0's runs printed nothing (fault 1), so they are not a price. The fixed code's check runs
  (stage0/faults/fault1/runs/, one seed, with the diagnostic log on a shared runner) are: the conventional lab's year
  is its price; in the automated lab it reached day 240 at about 0.76 times ``bofn7``'s CPU, and round 6f put pKGFN
  at 1.4-1.5 times BOFN late in the year, so ``bofn7``'s price, the range that ratio times its low to twice its high.
* ``random_uniform`` was not in stage 0: the pilot's measured year.
* Both random arms now search the capped region (fault 2), which stage 0's rows did not. Fault 2's capped check runs
  (seed 0, both variants, this session) cost 3.3 times seed 0's uncapped rows, on a runner that ran the same ``bofn7``
  run to day 322 1.56 times slower than its hosted runner (fault 3's rerun from day 0). So their prices are times the
  ratio of the two, about 2.1, the low end the uncapped measurement and the high end times the raw 3.3.

**Stages.** As the plan has them (``totals606.stages``): the full version is stage 2 (every method but the authors'
pKGFN, both labs, 16 seeds), 2b (16 more conventional seeds) and 2c (16 more automated seeds for the four methods in
the main comparisons); the cheaper keeps the core methods (both random searches, tiered, researcher-led, standard BO,
SAASBO and BOFN with reuse). Both keep standard BO and both random searches in every lab. The authors' pKGFN is a line
of its own.

**Wall time.** Hosted: stage 0 ran up to 57 jobs at once (five dispatches, 2026-12-31), two runs a job, so a stage
takes at least its CPU-hours over 2 x 40 to 2 x 57 run slots, and at least its longest run, chained in 5-hour jobs
(each link a re-dispatch). ORC: one batch job a run, so its longest run, if the cluster runs them all at once, plus
the queue. In the split (runs over 20 CPU-h on ORC), the hosted side is the hosted runs' own CPU.

**Used so far.** Stage 0's runs' own CPU (their rows), and the hosted jobs' time from the five dispatches' job lists
(``jobs_s0/``, from the GitHub API: each job's start and end), each job holding one runner of 4 vCPUs on 2 cores.
Everything is simulated.
"""
import json
import lzma
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
S0RUNS = PILOT / "stage0" / "results" / "runs"
sys.path.insert(0, str(HERE))
import totals606 as TT                                    # noqa: E402

LABS = ("vertical", "conventional")
LAB = {"vertical": "automated", "conventional": "conventional"}
CUT = {x["planner"]: x["cf"]["cpu_s"] / x["nf"]["cpu_s"]          # with the cut over without, one pair each
       for x in json.loads((PILOT / "stage0" / "slow" / "cutcheck_s0.json").read_text())}
CUT_FALLBACK = CUT["gpbo7"]                               # fault 5: gpbo7's cost of the cut's fallback (1.16)
CAL_CUT_240 = CUT["gpbo7_cal"]                            # gpbo7_cal's saving from the cut to day 240 (0.57)
CAL_LATE_RATIO = 0.95 / 5.54                              # seed 6's days 358-365 with the cut / the other seeds' uncut
HOSTED_SLOTS = (2 * 40, 2 * 57)                           # run slots: jobs at once x two runs a job
JOB_H = 5.0                                               # a hosted job's CPU-hours before it saves and stops


def s0_runs():
    """{(lab, arm, variant, horizon): [cpu-h, ...]} from stage 0's committed rows (rec.json's run CPU)."""
    sys.path.insert(0, str(PILOT / "stage0"))
    import paired_s0 as P
    out = {}
    for d in sorted(p for p in S0RUNS.iterdir() if p.is_dir()):
        p = P.parse(d.name)
        rec = d / f"{d.name}.rec.json"
        if p is None or not rec.exists() or p["screen"] != "pilot":
            continue
        h = (json.loads(rec.read_text()).get("cpu_run_s") or 0.0) / 3600
        out.setdefault((p["lab"], p["arm"], p["variant"], p["hz"] or 365), []).append(h)
    return out


def all_s0_cpu():
    """Every stage-0 run's own CPU, done or not (the crash from its memory log), in CPU-hours."""
    tot, n = 0.0, 0
    for d in sorted(p for p in S0RUNS.iterdir() if p.is_dir()):
        rec = d / f"{d.name}.rec.json"
        if rec.exists():
            tot += (json.loads(rec.read_text()).get("cpu_run_s") or 0.0) / 3600
            n += 1
            continue
        mx = d / f"{d.name}.mem.jsonl.xz"
        if mx.exists():
            L = [json.loads(x) for x in lzma.open(mx, "rt").read().splitlines() if x.strip()]
            tot += (L[-1].get("cpu_s") or 0.0) / 3600
            n += 1
    return tot, n


def pilot_days(lab, arm):
    C = json.loads((HERE / "cpu606.json").read_text())
    rows = [np.array(v["cpu_day_s"], float) for k, v in C.items()
            if k.startswith(f"{lab}_{arm}_s") and k[len(f"{lab}_{arm}_s"):].isdigit()]
    return rows


def pilot_late(lab, arm):
    """The pilot's mean CPU-hours over days 241 to 365 and to day 240, and its runs' year totals, with any run
    ``cpu606.json`` lacks (the pilot's ``vertical_gpbo7_cal_s6``, finished in stage 0) from its row's CPU less the
    other runs' mean to day 240."""
    P = pilot_days(lab, arm)
    p240 = float(np.mean([d[:241].sum() for d in P])) / 3600
    late = [float(d[241:].sum()) / 3600 for d in P]
    tot = [float(d.sum()) / 3600 for d in P]
    have = {k for k in json.loads((HERE / "cpu606.json").read_text())}
    for rd in sorted((PILOT / "results" / "runs").glob(f"{lab}_{arm}_s*")):
        if rd.name in have or not rd.name[len(f"{lab}_{arm}_s"):].isdigit():
            continue
        rec = rd / f"{rd.name}.rec.json"
        if rec.exists():
            h = (json.loads(rec.read_text()).get("cpu_run_s") or 0.0) / 3600
            late.append(h - p240)
            tot.append(h)
    return p240, float(np.mean(late)), tot


def _cpu_at(path, day):
    best = None
    for x in lzma.open(path, "rt").read().splitlines():
        if x.strip():
            d = json.loads(x)
            if d.get("day") is not None and d["day"] <= day:
                best = d
    return best["cpu_s"] / 3600


def cap_factor():
    """(factor, raw, runner): the random arms' CPU with the cap over without, corrected for the runner the check runs
    shared (fault 2's check runs; fault 3's rerun from day 0 against the same run on its hosted runner)."""
    F = PILOT / "stage0" / "faults"
    cap = json.loads((F / "fault2" / "capped_s0.json").read_text())
    unc = json.loads((F / "fault2" / "uncapped_s0.json").read_text())
    raw = float(np.mean([cap[k]["cpu_h"] / unc[k]["cpu_h"] for k in cap]))
    runner = _cpu_at(F / "fault3" / "rerun_from_d0.mem.jsonl.xz", 322) / _cpu_at(
        S0RUNS / "conventional_bofn7_pn_s2" / "conventional_bofn7_pn_s2.mem.jsonl.xz", 322)
    return raw / runner, raw, runner


def runner_hours():
    """Hosted runner-hours of the five dispatches (``jobs_s0/``: job name, start, end, outcome)."""
    from datetime import datetime
    h, n = 0.0, 0
    for p in sorted((HERE / "jobs_s0").glob("jobs_*.tsv")):
        for line in p.read_text().splitlines():
            x = line.split("\t")
            if len(x) >= 3 and x[1] and x[2]:
                a, b = (datetime.fromisoformat(t.replace("Z", "+00:00")) for t in x[1:3])
                h += (b - a).total_seconds() / 3600
                n += 1
    return h, n


def _tci(x):
    """90 % t-interval of a mean (a run's price); one run: half to twice it."""
    x = np.asarray(x, float)
    if len(x) < 2:
        return float(x[0]) * 0.5, float(x[0]) * 2.0
    from scipy import stats
    h = stats.t.ppf(0.95, len(x) - 1) * float(x.std(ddof=1)) / math.sqrt(len(x))
    return max(float(x.mean()) - h, 0.0), float(x.mean()) + h


def year1(S, lab, arm):
    y = _year1(S, lab, arm)
    if y is None or arm not in ("random_filtered", "random_uniform"):
        return y
    f, raw, runner = cap_factor()
    return (y[0] * f, y[1], y[2] * raw, y[3] * raw,
            f"{y[4]}; x{f:.1f} for the cap (fault 2's check runs, x{raw:.1f} on a runner {runner:.2f} times slower; "
            f"range x1 to x{raw:.1f})")


def _year1(S, lab, arm):
    """(price, low, high, a run's high end, basis), CPU-hours a run in year 1. Low and high bound the mean price (its
    90 % t-interval where stage 0 measured the year; the extrapolation's or estimate's range otherwise); a run's high
    end places a run (hosted or ORC) and sets the wall time."""
    m = S.get((lab, arm, "fixed", 365))
    if arm in ("pkgfn3_ga",):
        # stage 0's rows printed nothing (fault 1); the fixed code's check runs (seed 0, with the diagnostic log, on
        # this session's shared runner, so if anything high) are the measurement: conventional to day 365, automated
        # to day 240
        b, lo, hi, run_hi, _ = year1(S, lab, "bofn7")
        name = "conventional_pkgfn3_ga_s0" if lab == "conventional" else "vertical_pkgfn3_ga_s0_d240"
        mx = S0RUNS.parent.parent / "faults" / "fault1" / "runs" / name / f"{name}.mem.jsonl.xz"
        L_ = [json.loads(x) for x in lzma.open(mx, "rt").read().splitlines() if x.strip()]
        h = L_[-1]["cpu_s"] / 3600
        if lab == "conventional":
            return (h, lo, 2.0 * hi, 2.0 * run_hi,
                    f"fault 1's check run (1 run, fixed code, {h:.2f} CPU-h); range `bofn7`'s low to twice its high")
        b240 = float(np.mean(S[(lab, "bofn7", "fixed", 240)]))
        r = h / b240
        return (b, r * lo, 2.0 * hi, 2.0 * run_hi,
                f"`bofn7`'s price: fault 1's check run reached day 240 in {h:.2f} CPU-h, x{r:.2f} `bofn7`'s, and "
                f"round 6f put pKGFN at 1.4-1.5x BOFN late in the year; range x{r:.2f} `bofn7`'s low to x2 its high")
    if arm == "saasbo7" and lab == "vertical":
        b, lo, hi, run_hi, _ = year1(S, lab, "gpbo7_cal")
        return b * 2.0, lo * 1.6, hi * 2.0, run_hi * 2.0, "estimated: `gpbo7_cal` x2.0 (x1.6 to x2.0); never run here"
    if m:
        lo, hi = _tci(m)
        if arm in ("gpbo7", "gpbo7_score"):
            return (float(np.mean(m)) / CUT_FALLBACK, lo / CUT_FALLBACK, hi, max(m),
                    f"stage 0, {len(m)} runs, less the cut's fallback (/{CUT_FALLBACK:.2f}, one automated `gpbo7` "
                    f"pair; high end not)")
        return float(np.mean(m)), lo, hi, max(m), f"stage 0, {len(m)} run{'s' if len(m) > 1 else ''}"
    m240 = S.get((lab, arm, "fixed", 240))
    if m240 and lab == "vertical":
        ref = "bofn7" if arm == "bofn7_noreuse" else arm
        p240, plate, tot = pilot_late(lab, ref)
        spread = max(tot) / float(np.mean(tot))                 # a run's high over the mean
        s240 = float(np.mean(m240))
        if arm == "gpbo7_cal":
            r_lo, r_hi = CAL_LATE_RATIO, max(s240 / p240, CAL_CUT_240)
            r = math.sqrt(r_hi * r_lo)
            price = s240 + r * plate
            return (price, s240 + r_lo * plate, s240 + r_hi * plate, (s240 + r_hi * plate) * spread,
                    f"stage 0 to day 240 ({len(m240)} runs), then the pilot's days 241-365 ({len(tot)} seeds, "
                    f"{plate:.1f} CPU-h) x{r:.2f}; range x{r_lo:.2f} (the cut late, across seeds) to x{r_hi:.2f} "
                    f"(the cut's saving to day 240 only)")
        b_rs = [x / p240 for x in S[(lab, "bofn7", "fixed", 240)]]
        r = s240 / p240
        price = s240 + r * plate
        r_top = max(1.0, max(b_rs))
        lo, hi = s240 + min(b_rs) * plate, s240 + r_top * plate
        if arm == "bofn7_noreuse":
            return (price, min(lo, price), hi, hi * spread,
                    f"stage 0 to day 240 (1 run), then the pilot's `bofn7` days 241-365 x{r:.2f}; range "
                    f"`bofn7`'s lowest ratio, x{min(b_rs):.2f}, to x{r_top:.2f} (its highest, or the pilot's late "
                    f"days)")
        return (price, lo, hi, hi * spread,
                f"stage 0 to day 240 ({len(m240)} run{'s' if len(m240) > 1 else ''}), then the pilot's days 241-365 "
                f"({plate:.1f} CPU-h) x{r:.2f}, stage 0 over the pilot to day 240; range x{min(b_rs):.2f} to "
                f"x{r_top:.2f} (its lowest and highest runs, and at least x1, the pilot's late days: the drop not "
                f"lasting)")
    P = pilot_days(lab, arm)
    if P:
        t = [d.sum() / 3600 for d in P]
        lo, hi = _tci(t)
        return float(np.mean(t)), lo, hi, max(t), f"the pilot, {len(t)} runs (not in stage 0)"
    return None


def where(h_hi):
    return "hosted" if h_hi <= 20 else "ORC"


def price(stages, Y1):
    out = []
    for st in stages:
        tot = np.zeros(3)
        n = 0
        longest = 0.0
        hosted = orc = 0.0
        for lab, arm, Y in st["runs"]:
            if arm == "pkgfn_authors" or Y != 1:
                continue
            k = st.get("seeds", 16) * st.get("cases", 1)
            p = np.array(Y1[(lab, arm)][:3])
            run_hi = Y1[(lab, arm)][3]
            tot += k * p
            n += k
            longest = max(longest, run_hi)
            if where(run_hi) == "hosted":
                hosted += k * p[0]
            else:
                orc += k * p[0]
        out.append(dict(stage=st["stage"], runs=n, h=tot[0], lo=tot[1], hi=tot[2], longest_hi=longest,
                        hosted=hosted, orc=orc))
    return out


def _days(h):
    """Wall days for h CPU-hours of one run chained through hosted jobs: 1.25 to 2 times its CPU (re-dispatch gaps)."""
    a, b = math.ceil(h * 1.25 / 24), math.ceil(h * 2.0 / 24)
    return f"about {a} day{'s' if a > 1 else ''}" if a == b else f"about {a} to {b} days"


def wall(total, longest):
    """Hosted: (fastest, slowest) hours; ORC: the longest run."""
    h_fast = max(total / HOSTED_SLOTS[1], longest)
    h_slow = max(total / HOSTED_SLOTS[0], longest) + JOB_H * 0     # chained links add re-dispatch delays, not CPU
    links = math.ceil(longest / JOB_H)
    return h_fast, h_slow, links


def main():
    S = s0_runs()
    arms = [m[1] for m in TT.METHODS if m[1] != "pkgfn_authors"]
    Y1 = {}
    L = ["# PR 606: stage 2 re-priced from stage 0's measured CPU (2026-12-31; simulated)", "",
         "Written by `reprice_s0.py`. **Re-priced on 2026-12-31 from stage 0's measured CPU** (its committed rows, "
         "the code stage 2 would run, two runs a hosted runner); this supersedes the year-1 column of `costs606.md`, "
         "which came from the pilot. Later years are still the pilot's projections (`costs606.md`). The basis of "
         "each price is in the table; the script's docstring gives the rules. Everything is simulated.", "",
         "| Method | Lab | Year 1, CPU-h a run | Range of the mean | A run, high end | Where (a run over 20 CPU-h goes to ORC) | Basis |", "|---|---|---|---|---|---|---|"]
    names = {m[1]: m[0] for m in TT.METHODS}
    for arm in arms:
        for lab in LABS:
            y = year1(S, lab, arm)
            Y1[(lab, arm)] = y
            L.append(f"| {names[arm]} (`{arm}`) | {LAB[lab]} | {y[0]:.2f} | {y[1]:.2f} to {y[2]:.2f} | {y[3]:.1f} | "
                     f"{where(y[3])} | {y[4]} |")
    res = {}
    for version in ("recommended", "cheaper"):
        st = [s for s in TT.stages(version) if s["stage"].startswith("2")]
        res[version] = price(st, Y1)
    L += ["", "**Stage 2 (year 1), re-priced.** The authors' pKGFN is not in these totals (its own line, plan606.md "
          "section 9). CPU-hours; the range sums each method's range of the mean over its runs "
          "(the extrapolations and estimates dominate it). Hosted and ORC: where each run would go by its high end.", "",
          "| Version | Stage | Runs | CPU-h | Range | Hosted / ORC | Longest run, CPU-h (high end) |", "|---|---|---|---|---|---|---|"]
    summary = {}
    for version, label in (("recommended", "Full"), ("cheaper", "Cheaper")):
        V = res[version]
        th = sum(s["h"] for s in V)
        tl = sum(s["lo"] for s in V)
        tu = sum(s["hi"] for s in V)
        longest = max(s["longest_hi"] for s in V)
        n = sum(s["runs"] for s in V)
        for s in V:
            L.append(f"| {label} | {s['stage']} | {s['runs']} | {s['h']:,.0f} | {s['lo']:,.0f} to {s['hi']:,.0f} | "
                     f"{s['hosted']:,.0f} / {s['orc']:,.0f} | {s['longest_hi']:.1f} |")
        summary[label] = dict(runs=n, h=th, lo=tl, hi=tu, longest_hi=longest)
        L.append(f"| **{label}, all of stage 2** | | **{n}** | **{th:,.0f}** | **{tl:,.0f} to {tu:,.0f}** | "
                 f"{sum(x['hosted'] for x in V):,.0f} / {sum(x['orc'] for x in V):,.0f} | {longest:.1f} |")
    L += ["", "**Wall time.** Hosted runners: the CPU over the run slots (2 runs a job x 40 to 57 jobs at once, as "
          "stage 0 saw), but never less than the longest run, which runs as a chain of 5-hour jobs, each link a "
          "re-dispatch (a person, or a scheduled dispatch, has to start it). ORC: one batch job a run; if all start "
          "at once, the longest run, plus the queue. The long runs are the automated lab's model-based planners "
          "with fully Bayesian or network models (`gpbo7_cal`, SAASBO, BOFN, pKGFN).", "",
          "| Version | CPU-h | Hosted only: wall time | Hosted, with runs over 20 CPU-h on ORC | ORC only, all at once |",
          "|---|---|---|---|---|"]
    for label, s_ in summary.items():
        V = res["recommended" if label == "Full" else "cheaper"]
        bulk = s_["h"] / HOSTED_SLOTS[1], s_["h"] / HOSTED_SLOTS[0]
        lng = s_["longest_hi"]
        links = math.ceil(lng / JOB_H)
        host_long = max(y[3] for k, y in Y1.items() if where(y[3]) == "hosted")
        host_bulk = sum(x["hosted"] for x in V) / HOSTED_SLOTS[0]
        hl = math.ceil(host_long / JOB_H)
        L.append(f"| {label} | {s_['h']:,.0f} ({s_['lo']:,.0f} to {s_['hi']:,.0f}) | the bulk in {bulk[0]:.0f} to "
                 f"{bulk[1]:.0f} h; the longest run {lng:.0f} CPU-h, {links} links of 5 h: {_days(lng)} | "
                 f"hosted: its own {sum(x['hosted'] for x in V):,.0f} CPU-h in about {host_bulk:.0f} h, its longest "
                 f"run {host_long:.0f} CPU-h ({hl} link{'s' if hl > 1 else ''}): {_days(max(host_long, host_bulk))}; "
                 f"ORC's longest about {lng:.0f} h plus the queue | about {lng:.0f} h ({lng / 24:.1f} days) plus "
                 f"the queue |")
    s0, n0 = all_s0_cpu()
    rh, nj = runner_hours()
    L += ["", f"**Stage 0's own CPU** (every run, the crash to its last record): {s0:.1f} CPU-h over {n0} runs. "
          f"**Hosted jobs' time**, the five dispatches (`jobs_s0/`, the MS&T level's included): {rh:.1f} "
          f"runner-hours over {nj} jobs, each a runner of 4 vCPUs on 2 cores ({2 * rh:.0f} core-hours).", ""]
    (HERE / "costs_s0.md").write_text("\n".join(L) + "\n")
    (HERE / "costs_s0.json").write_text(json.dumps(dict(
        year1={f"{k[0]}|{k[1]}": dict(h=v[0], lo=v[1], hi=v[2], run_hi=v[3], basis=v[4], where=where(v[3]))
               for k, v in Y1.items()},
        stages=res, summary=summary, stage0_cpu_h=s0, stage0_runs=n0, runner_hours=rh, jobs=nj), indent=1) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
