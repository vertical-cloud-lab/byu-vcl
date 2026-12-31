"""PR 606: stage 2 re-priced from stage 0's measured CPU (2026-12-31), with ranges and wall times, and the CPU-hours
used so far against the 285 approved.

    cd vertical-lab
    python out/twin6/checks/pilot606/plan/reprice_s0.py      # -> plan/costs_s0.md, plan/costs_s0.json

**Year 1, a run.** Stage 0 ran every arm with the code stage 2 would run (the noise fixes, round 8's engine, the
speed cut, two runs a hosted runner), so its measured CPU is the price where it ran the whole year: the mean over its
seeds of the new noise handling (``noise=fixed``), the range its lowest to its highest run. Corrections and gaps:

* ``gpbo7`` and ``gpbo7_score``: stage 0's runs carry the speed cut's fallback (fault 5, stage0/faults/faults_s0.md),
  measured at +16 % for ``gpbo7`` on one CPU; the price divides by 1.16, the high end is the slowest measured run.
* Automated ``gpbo7_cal``, ``bofn7`` and ``bofn7_noreuse`` ran to day 240 in stage 0. Days 241 to 365 are the
  pilot's own CPU for those days (mean over its seeds, ``cpu606.json``) times a ratio: for ``bofn7`` (no speed cut)
  stage 0's CPU to day 240 over the pilot's, the range the pilot's own spread of 365-day over 240-day CPU; for
  ``gpbo7_cal`` (the cut saves more as the data grow) a range from stage 0's ratio to day 240 (0.44, no further
  saving: the high end) to the ratio the pilot's ``vertical_gpbo7_cal_s6`` measured over days 358 to 365 with the cut
  (0.95 CPU-h against the pilot's 5.54 mean for those days: the low end), the price their geometric mean.
* Automated ``saasbo7`` never ran in the automated lab: the plan's basis, 2.0 times ``gpbo7_cal`` (a NUTS refit of all
  four models), low end 1.6 times (stage 0's conventional ratio of the two).
* ``pkgfn3_ga``: stage 0's runs printed nothing (fault 1), so they are not a price. The fixed code's check runs
  (stage0/faults/fault1/runs/, one seed, with the diagnostic log on a shared runner) are: the conventional lab's year
  is its price; in the automated lab it reached day 240 at 0.77 times ``bofn7``'s CPU, and round 6f put pKGFN at
  1.4-1.5 times BOFN late in the year, so ``bofn7``'s price, the range 0.77 times its low to twice its high.
* ``random_uniform`` was not in stage 0: the pilot's measured year.

**Stages.** As the plan has them (``totals606.stages``): the full version is stage 2 (every method but the authors'
pKGFN, both labs, 16 seeds), 2b (16 more conventional seeds) and 2c (16 more automated seeds for the four methods in
the main comparisons); the cheaper keeps the core methods (both random searches, tiered, researcher-led, standard BO,
SAASBO and BOFN with reuse). Both keep standard BO and both random searches in every lab. The authors' pKGFN is a line
of its own.

**Wall time.** Hosted: stage 0 ran up to 57 jobs at once (five dispatches, 2026-12-31), two runs a job, so a stage
takes at least its CPU-hours over 2 x 40 to 2 x 57 run slots, and at least its longest run, chained in 5-hour jobs
(each link a re-dispatch). ORC: one batch job a run, so its longest run, if the cluster runs them all at once, plus
the queue. Everything is simulated.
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
CUT_FALLBACK = 1.16                                       # fault 5: gpbo7's measured cost of the cut's fallback
CAL_LATE_RATIO = 0.95 / 5.54                              # s6's days 358-365 with the cut / the pilot's mean uncut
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


def _tci(x):
    """90 % t-interval of a mean (a run's price); one run: half to twice it."""
    x = np.asarray(x, float)
    if len(x) < 2:
        return float(x[0]) * 0.5, float(x[0]) * 2.0
    from scipy import stats
    h = stats.t.ppf(0.95, len(x) - 1) * float(x.std(ddof=1)) / math.sqrt(len(x))
    return max(float(x.mean()) - h, 0.0), float(x.mean()) + h


def year1(S, lab, arm):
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
                    f"stage 0, {len(m)} runs, less the cut's fallback (/1.16; high end not)")
        return float(np.mean(m)), lo, hi, max(m), f"stage 0, {len(m)} run{'s' if len(m) > 1 else ''}"
    m240 = S.get((lab, arm, "fixed", 240))
    if m240 and lab == "vertical":
        ref = "bofn7" if arm == "bofn7_noreuse" else arm
        P = pilot_days(lab, ref)
        p240 = float(np.mean([d[:241].sum() for d in P])) / 3600
        plate = float(np.mean([d[241:].sum() for d in P])) / 3600
        spread = max(d.sum() for d in P) / float(np.mean([d.sum() for d in P]))     # a run's high over the mean
        s240 = float(np.mean(m240))
        if arm == "gpbo7_cal":
            r_hi, r_lo = s240 / p240, CAL_LATE_RATIO
            r = math.sqrt(r_hi * r_lo)
            price = s240 + r * plate
            return (price, s240 + r_lo * plate, s240 + r_hi * plate, (s240 + r_hi * plate) * spread,
                    f"stage 0 to day 240 ({len(m240)} runs), then the pilot's days 241-365 x{r:.2f} (x{r_lo:.2f} "
                    f"to x{r_hi:.2f}: how much more the cut saves late)")
        rs = [x / p240 for x in m240]
        r = s240 / p240
        price = s240 + r * plate
        if arm == "bofn7_noreuse":                      # one run: up to `bofn7`'s own price (the plan's basis)
            b = year1(S, lab, "bofn7")
            return (price, price, max(price, b[0]), max(price, b[0]) * spread,
                    f"stage 0 to day 240 (1 run), then the pilot's `bofn7` days 241-365 x{r:.2f}; high end "
                    f"`bofn7`'s price (the same models)")
        return (price, s240 + min(rs) * plate, s240 + max(rs) * plate, price * spread,
                f"stage 0 to day 240 ({len(m240)} run{'s' if len(m240) > 1 else ''}), then the pilot's days 241-365 "
                f"x{r:.2f} (x{min(rs):.2f} to x{max(rs):.2f}, stage 0's runs against the pilot's to day 240)")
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
        L.append(f"| {label} | {s_['h']:,.0f} ({s_['lo']:,.0f} to {s_['hi']:,.0f}) | the bulk in {bulk[0]:.0f} to "
                 f"{bulk[1]:.0f} h; the longest run {lng:.0f} CPU-h, {links} links of 5 h: {_days(lng)} | "
                 f"hosted {_days(max(host_long, bulk[1]))} ({math.ceil(host_long / JOB_H)} link{"s" if math.ceil(host_long / JOB_H) > 1 else ""} at most); ORC's "
                 f"longest about {lng:.0f} h plus the queue | about {lng:.0f} h ({lng / 24:.1f} days) plus the "
                 f"queue |")
    s0, n0 = all_s0_cpu()
    L += ["", f"**Stage 0's own CPU** (every run, the crash to its last record): {s0:.1f} CPU-h over {n0} runs.", ""]
    (HERE / "costs_s0.md").write_text("\n".join(L) + "\n")
    (HERE / "costs_s0.json").write_text(json.dumps(dict(
        year1={f"{k[0]}|{k[1]}": dict(h=v[0], lo=v[1], hi=v[2], run_hi=v[3], basis=v[4], where=where(v[3]))
               for k, v in Y1.items()},
        stages=res, summary=summary, stage0_cpu_h=s0, stage0_runs=n0), indent=1) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
