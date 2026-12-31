"""PR 606: stage 2 re-priced from stage 0's measured CPU (2026-12-31), with ranges and wall times, and the CPU-hours
used so far against the 285 approved.

**Updated on 2026-12-31, evening, after the two checks of the fixes** (runs 52954273732, 52954277432 and 52993682767):

* automated ``gpbo7_cal`` and ``bofn7``: the full-year check (``fullyear_s0.py``): seed 0's measured year against the
  pilot's seed 0, scaled to the pilot's mean; this replaces the extrapolation past day 240 described below;
* automated ``bofn7_noreuse``: ``bofn7``'s price times its one run's CPU to day 240 over ``bofn7``'s mean there;
* automated ``saasbo7``: still an estimate, 2.5 times ``gpbo7_cal``'s new price (1.6 to 4; ``fullyear_s0.md``
  section 4); the twin's pKGFN still an estimate from ``bofn7``'s (below);
* ``random_filtered``: stage 0's rows now have the cap (rerun), so measured; ``random_uniform``: the pilot's year
  times the cap's measured cost in ``random_filtered`` (1.5 in the conventional lab, 1.3 in the automated; range x1
  to x1.5), replacing fault 2's x2.1 estimate;
* the CPU used counts the two checks' dispatches and this session; the wall time on hosted runners alone assumes
  ``JOBS_AT_ONCE`` jobs at once and stage 2's workflow re-dispatching itself (``ci/stage2_606.yml``, ``chain``).

The text below, from the morning, is kept: it says how the rest of the prices were made.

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
# 2026-12-31, evening: the full-year check (fullyear_s0.py) prices automated gpbo7_cal and bofn7; SAASBO over gpbo7_cal
# in the automated lab (price, low, high; fullyear_s0.md section 4)
FY = json.loads((HERE / "fullyear_s0.json").read_text()) if (HERE / "fullyear_s0.json").exists() else {}
SAAS_X = (2.5, 1.6, 4.0)
# stage 2 on hosted runners alone: jobs at once (stage 0 reached 57; other work shares the org's runners), a link's
# hours of running (the workflow's ``hours``) and its overhead (set-up, uploads, the next dispatch's queue), hours
JOBS_AT_ONCE = (20, 40)
LINK_H, LINK_GAP_H = 4.5, 0.4
S0SUP = PILOT / "stage0" / "results" / "superseded"
CHECK_RUNS = {"52954273732": "the fix checks (24 capped random_filtered, bofn7_pn_s3_d240)",
              "52954277432": "the full-year check, first dispatch", "52993682767": "the full-year check, second dispatch"}
# this session (2026-12-31 from 20:17 UTC), its runner's own CPU and time (/proc/stat's busy time and the uptime),
# measured at 22:24 UTC, near its end (the last minutes, writing the summary, are not in it)
THIS_SESSION = dict(cpu_h=1.09, runner_h=2.11)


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


def _run_cpu(d):
    rec = d / f"{d.name}.rec.json"
    if rec.exists():
        return (json.loads(rec.read_text()).get("cpu_run_s") or 0.0) / 3600
    mx = d / f"{d.name}.mem.jsonl.xz"
    if mx.exists():
        L = [json.loads(x) for x in lzma.open(mx, "rt").read().splitlines() if x.strip()]
        return (L[-1].get("cpu_s") or 0.0) / 3600
    return None


def all_s0_cpu(which="five"):
    """The hosted stage-0 runs' own CPU, done or not (the crash from its memory log), in CPU-hours: ``five``, the
    five dispatches' runs (in ``runs/`` or, if replaced since, ``superseded/``); ``checks``, the three dispatches that
    checked the fixes (their runs carry ``dispatch.txt``)."""
    tot, n = 0.0, 0
    for root in (S0RUNS, S0SUP):
        if not root.exists():
            continue
        for d in sorted(p for p in root.iterdir() if p.is_dir()):
            disp = (d / "dispatch.txt").read_text().strip() if (d / "dispatch.txt").exists() else None
            if (which == "five") != (disp is None):
                continue
            if root == S0SUP and d.name.startswith(("conventional_pkgfn3_ga", "vertical_pkgfn3_ga")) and which != "five":
                continue
            h = _run_cpu(d)
            if h is not None:
                tot += h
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


def cap_measured(lab):
    """The cap's measured cost (2026-12-31, evening): ``random_filtered``'s capped hosted runs over the uncapped rows
    they replaced, the same names, both noise variants (``runs/`` over ``superseded/``)."""
    a = b = 0.0
    for d in sorted(S0SUP.glob(f"{lab}_random_filtered*")):
        new = S0RUNS / d.name
        if new.exists() and _run_cpu(new) and _run_cpu(d):
            a += _run_cpu(new)
            b += _run_cpu(d)
    return a / b if b else None


def cap_factor():
    """(factor, raw, runner): the random arms' CPU with the cap over without, corrected for the runner the check runs
    shared (fault 2's check runs; fault 3's rerun from day 0 against the same run on its hosted runner). Superseded on
    2026-12-31, evening, by ``cap_measured``; kept for the morning's record."""
    F = PILOT / "stage0" / "faults"
    cap = json.loads((F / "fault2" / "capped_s0.json").read_text())
    unc = json.loads((F / "fault2" / "uncapped_s0.json").read_text())
    raw = float(np.mean([cap[k]["cpu_h"] / unc[k]["cpu_h"] for k in cap]))
    runner = _cpu_at(F / "fault3" / "rerun_from_d0.mem.jsonl.xz", 322) / _cpu_at(
        S0RUNS / "conventional_bofn7_pn_s2" / "conventional_bofn7_pn_s2.mem.jsonl.xz", 322)
    return raw / runner, raw, runner


def runner_hours(which="five"):
    """Hosted runner-hours (``jobs_s0/``: job name, start, end, outcome): ``five``, the five dispatches (stage 0's
    four and the MS&T level's); ``checks``, the three that checked the fixes."""
    from datetime import datetime
    h, n = 0.0, 0
    for p in sorted((HERE / "jobs_s0").glob("jobs_*.tsv")):
        if (p.stem.split("_")[1] in CHECK_RUNS) != (which == "checks"):
            continue
        for line in p.read_text().splitlines():
            x = line.split("\t")
            if len(x) >= 4 and x[3] == "skipped":
                continue
            if len(x) >= 3 and x[1] and x[2] and x[1] != "null":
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
    if y is None or arm != "random_uniform":
        return y                        # random_filtered: stage 0's rows have the cap since the evening's rerun
    f = cap_measured(lab)
    top = max(cap_measured(x) for x in LABS)
    return (y[0] * f, y[1], y[2] * top, y[3] * top,
            f"*estimated* for the cap: {y[4]}, x{f:.2f} (the cap's measured cost in `random_filtered`, this lab; "
            f"range x1 to x{top:.2f})")


def _year1(S, lab, arm):
    """(price, low, high, a run's high end, basis), CPU-hours a run in year 1. Low and high bound the mean price (its
    90 % t-interval where stage 0 measured the year; the extrapolation's or estimate's range otherwise); a run's high
    end places a run (hosted or ORC) and sets the wall time."""
    m = S.get((lab, arm, "fixed", 365))
    if lab == "vertical" and arm in ("gpbo7_cal", "bofn7") and arm in FY:
        x = FY[arm]
        return (x["price"], x["lo"], x["hi"], x["run_hi"],
                f"the full-year check (`fullyear_s0.md`): seed 0's year {x['s0_year']:.2f} CPU-h is x{x['ratio']:.3f} the "
                f"pilot's seed 0, times the pilot's mean of {x['pilot_mean']:.1f}; range: seed 0 itself or that ratio on "
                f"the pilot mean's 90 % interval, the high end x{1.25:g} for a slower CPU")
    if lab == "vertical" and arm == "bofn7_noreuse" and "bofn7" in FY and S.get((lab, arm, "fixed", 240)):
        b = year1(S, lab, "bofn7")
        q = float(np.mean(S[(lab, arm, "fixed", 240)])) / float(np.mean(S[(lab, "bofn7", "fixed", 240)]))
        return (b[0] * q, b[1] * min(q, 1.0), b[2] * max(q, 1.0), b[3] * max(q, 1.0),
                f"*estimated*: `bofn7`'s price x{q:.2f}, its one run's CPU to day 240 over `bofn7`'s mean there (4 "
                f"runs); range "
                f"`bofn7`'s, x{min(q, 1.0):.2f} at the low end")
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
                f"*estimated*: `bofn7`'s price; fault 1's check run reached day 240 in {h:.2f} CPU-h, x{r:.2f} "
                f"`bofn7`'s, and "
                f"round 6f put pKGFN at 1.4-1.5x BOFN late in the year; range x{r:.2f} `bofn7`'s low to x2 its high")
    if arm == "saasbo7" and lab == "vertical":
        b, lo, hi, run_hi, _ = year1(S, lab, "gpbo7_cal")
        k, k_lo, k_hi = SAAS_X
        return (b * k, lo * k_lo, hi * k_hi, run_hi * k_hi,
                f"*estimated*: `gpbo7_cal` x{k:g} (x{k_lo:g} to x{k_hi:g}): it fits all four models fully Bayesian, and "
                "fits were 35 % of a `gpbo7_cal` decision with the cut (`fullyear_s0.md` section 4); never run here")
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


RATE = 1.0               # a run's CPU-hours per wall-hour, two runs on a 4-vCPU runner (the full-year check's bofn7:
#                          16,251 CPU-s in its first 4.5-hour link)
JOB_SETUP_H = 0.15       # a job's own set-up, restore and uploads, hours
DISPATCH_GAP_H = 0.25    # one dispatch's last job to the next dispatch's first (collect, re-dispatch, plan), hours
MAX_PACKS = 256          # GitHub's limit on a matrix's jobs, so on one dispatch's packs


def simulate(cpu, jobs, link_h=LINK_H):
    """(wall hours, dispatches) for runs of the given CPU-hours on hosted runners alone, as ``ci/stage2_606.yml`` runs
    them: dispatches one after another (each re-dispatches the next), each taking the unfinished runs, the most
    remaining first, two a job (most with most), at most ``MAX_PACKS`` jobs, ``jobs`` at once, each job running up to
    ``link_h`` hours and then saving. A dispatch ends with its last job, so a long run's links follow one another."""
    rem = [c for c in cpu if c > 1e-9]
    wall, nd = 0.0, 0
    while rem:
        nd += 1
        rem.sort(reverse=True)
        packs = [rem[i:i + 2] for i in range(0, len(rem), 2)][:MAX_PACKS]
        left = rem[2 * len(packs):]
        slots = [0.0] * min(jobs, len(packs))
        nxt = []
        for pk in packs:
            t = min(link_h, max(pk) / RATE) + JOB_SETUP_H
            k = min(range(len(slots)), key=slots.__getitem__)
            slots[k] += t
            nxt += [c - link_h * RATE for c in pk if c - link_h * RATE > 1e-9]
        wall += max(slots) + DISPATCH_GAP_H
        rem = nxt + left
    return wall, nd


def stage_runs(version, Y1, scenario):
    """Every year-1 run of the version's stage 2 (2, 2b, 2c), at its method's price (``price``) or the high end of the
    price's range (``high``), with one run a method and lab at a run's high end (the tail)."""
    k = {}
    for st in TT.stages(version):
        if not st["stage"].startswith("2"):
            continue
        for lab, arm, Y in st["runs"]:
            if arm == "pkgfn_authors" or Y != 1:
                continue
            k[(lab, arm)] = k.get((lab, arm), 0) + st.get("seeds", 16) * st.get("cases", 1)
    out = []
    for key, n in k.items():
        y = Y1[key]
        base = y[0] if scenario == "price" else y[2]
        out += [base] * (n - 1) + [max(y[3], base)]
    return out


def links(h):
    return math.ceil(h / (LINK_H * RATE))


# CPU-hours used against the 285 approved, the entries not computed here (plan606.md section 9, morning of 2026-12-31)
USED_FIXED = dict(
    sterling_five=145.0,       # his count of the five dispatches (rows about 125, plus tests, setup, one lost machine)
    msnt_runs=26.2,            # the MS&T level's runs on hosted runners (../msnt/results/)
    earlier_sessions=18.8,     # session runners to 05:05 UTC (17.2) and the 06:30 session (1.6), their busy CPU
    morning_checks_cpu=5.5,    # the morning session's checks of the fixes (faults 1 to 3), its runs' CPU
    morning_checks_core=4.6,   # the same session's runner, 2.3 hours on 2 cores
)


def used_table(Lout):
    s0, n0 = all_s0_cpu("five")
    c0, m0 = all_s0_cpu("checks")
    rh, nj = runner_hours("five")
    rc, mc = runner_hours("checks")
    ts = THIS_SESSION
    sess_cpu = ts.get("cpu_h")
    sess_core = None if ts.get("runner_h") is None else 2 * ts["runner_h"]
    F = USED_FIXED
    a = F["sterling_five"] + c0 + F["earlier_sessions"] + F["morning_checks_cpu"] + (sess_cpu or 0.0)
    b = 2 * rh + 2 * rc + F["earlier_sessions"] + F["morning_checks_core"] + (sess_core or 0.0)
    fmt = (lambda x, d=1: "not yet recorded" if x is None else f"{x:.{d}f}")
    Lout += [
        "", "**CPU-hours used so far, against the 285 approved** (2026-12-31, evening). Two ways to count, as in the "
        "morning: the runs' own CPU, as Sterling counts the rows, or the hosted runners' time (a job holds a runner "
        "of 4 vCPUs on 2 cores, so twice its hours), which takes in tests, set-up and idle time.", "",
        "| What | The runs' CPU | Runner time, core-hours | Source |", "|---|---|---|---|",
        f"| Stage 0's five hosted dispatches, as Sterling counts them (the rows' CPU, {s0:.1f} over {n0} runs, "
        f"the replaced rows included, and the MS&T level's {F['msnt_runs']:.1f}, plus his allowance) | about "
        f"{F['sterling_five']:.0f} | {2 * rh:.0f} ({rh:.1f} runner-hours, {nj} jobs) | his note on PR 606; "
        "`jobs_s0/` |",
        f"| The three dispatches that checked the fixes (52954273732; 52954277432 and 52993682767, the full year), "
        f"{m0} runs | {c0:.1f} | {2 * rc:.1f} ({rc:.2f} runner-hours, {mc} jobs) | `../stage0/results/runs/` "
        "(`dispatch.txt`); `jobs_s0/` |",
        f"| Earlier sessions' runners (to 05:05 UTC, and 06:30) | {F['earlier_sessions']:.1f} | at least "
        f"{F['earlier_sessions']:.1f} (their busy CPU) | plan606.md section 9 |",
        f"| The morning session's checks of faults 1 to 3 | about {F['morning_checks_cpu']:.1f} | "
        f"{F['morning_checks_core']:.1f} | `../stage0/faults/` |",
        f"| This session (collecting, re-pricing, stage 2's files and their tests) | {fmt(sess_cpu, 2)} | "
        f"{fmt(sess_core)} | this runner (`/proc/stat`, uptime) |",
        f"| **Total** | **about {a:.0f} of 285** (about {285 - a:.0f} left) | **at least about {b:.0f} of 285** "
        f"(at most about {285 - b:.0f} left) | |"]
    return dict(runs_cpu=a, core_h=b, five_rows=s0, five_runs=n0, checks_cpu=c0, checks_runs=m0,
                five_runner_h=rh, five_jobs=nj, checks_runner_h=rc, checks_jobs=mc, this_session=ts)


def main():
    S = s0_runs()
    arms = [m[1] for m in TT.METHODS if m[1] != "pkgfn_authors"]
    Y1 = {}
    L = ["# PR 606: stage 2 re-priced from stage 0's measured CPU (2026-12-31; simulated)", "",
         "Written by `reprice_s0.py`. **Re-priced on 2026-12-31, evening, after the checks of the fixes** (the "
         "full-year check, `fullyear_s0.md`, prices the automated lab's `gpbo7_cal` and `bofn7`; the capped reruns "
         "price both random searches). It supersedes the morning's version of this file and the year-1 column of "
         "`costs606.md`, which came from the pilot. Later years are still the pilot's projections. The basis of each "
         "price is in the table; the script's docstring gives the rules. *Estimated* marks a price from another "
         "method's, not measured for its own method in this lab. Everything is simulated.", "",
         f"| Method | Lab | Year 1, CPU-h a run | Range of the mean | A run, high end | Links of {LINK_H:g} h at the high "
         "end | Basis |", "|---|---|---|---|---|---|---|"]
    names = {m[1]: m[0] for m in TT.METHODS}
    for arm in arms:
        for lab in LABS:
            y = year1(S, lab, arm)
            Y1[(lab, arm)] = y
            L.append(f"| {names[arm]} (`{arm}`) | {LAB[lab]} | {y[0]:.2f} | {y[1]:.2f} to {y[2]:.2f} | {y[3]:.1f} | "
                     f"{links(y[3])} | {y[4]} |")
    res = {}
    for version in ("recommended", "cheaper"):
        st = [s for s in TT.stages(version) if s["stage"].startswith("2")]
        res[version] = price(st, Y1)
        for s_ in res[version]:         # totals606's label predates the authors' pKGFN getting its own line
            s_["stage"] = s_["stage"].replace(" (the authors' pKGFN in the conventional lab only)",
                                              " (not the authors' pKGFN, priced on its own line)")
    L += ["", "**Stage 2 (year 1), re-priced.** The authors' pKGFN is not in these totals (its own line, plan606.md "
          "section 9). CPU-hours; the range sums each method's range of the mean over its runs.", "",
          "| Version | Stage | Runs | CPU-h | Range | Longest run, CPU-h (high end) |", "|---|---|---|---|---|---|"]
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
                     f"{s['longest_hi']:.1f} |")
        summary[label] = dict(runs=n, h=th, lo=tl, hi=tu, longest_hi=longest,
                              over20=sum(x["orc"] for x in V))
        L.append(f"| **{label}, all of stage 2** | | **{n}** | **{th:,.0f}** | **{tl:,.0f} to {tu:,.0f}** | "
                 f"{longest:.1f} |")
    L += ["", f"**Wall time on GitHub-hosted runners alone** (no ORC). Every run fits: the longest is a chain of "
          f"{LINK_H:g}-hour links, each saving a checkpoint the next one resumes, and stage 2's workflow "
          "(`vertical-lab/ci/stage2_606.yml`, input `chain`) re-dispatches itself until nothing is left or a dispatch makes no "
          f"progress. Assumed: {JOBS_AT_ONCE[0]} or {JOBS_AT_ONCE[1]} jobs at once (stage 0 reached 57; other work "
          f"shares the organization's runners), two runs a job, {RATE:g} CPU-hour a run per hour, {JOB_SETUP_H:g} h of "
          f"set-up a job and {DISPATCH_GAP_H:g} h between dispatches, at most {MAX_PACKS} jobs a dispatch, the runs "
          "with the most left first. *At the prices*: every run at its method's price, but one run a method and lab "
          "at a run's high end; *at the high ends*: every run at the high end of its price's range, the same tail. "
          "Simulated dispatch by dispatch (`simulate`); queue waits, lost runners and reruns come on top.", "",
          f"| Version | CPU-h | {JOBS_AT_ONCE[0]} jobs at once: at the prices | at the high ends | "
          f"{JOBS_AT_ONCE[1]} jobs at once: at the prices | at the high ends | Longest run (high end) |",
          "|---|---|---|---|---|---|---|"]
    walls = {}
    for version, label in (("recommended", "Full"), ("cheaper", "Cheaper")):
        s_ = summary[label]
        cells = []
        for J in JOBS_AT_ONCE:
            for sc in ("price", "high"):
                w, nd = simulate(stage_runs(version, Y1, sc), J)
                walls[f"{label}|{J}|{sc}"] = dict(hours=w, dispatches=nd)
                cells.append(f"{w / 24:.1f} days ({nd} dispatches)")
        L.append(f"| {label} | {s_['h']:,.0f} ({s_['lo']:,.0f} to {s_['hi']:,.0f}) | " + " | ".join(cells) +
                 f" | {s_['longest_hi']:.0f} CPU-h, {links(s_['longest_hi'])} links |")
    lng = summary["Full"]["longest_hi"]
    L += ["", f"ORC is no longer needed for stage 2. On ORC, one batch job a run, it would take the longest run, about "
          f"{lng:.0f} h ({lng / 24:.1f} days) at its high end, plus the queue. Hosted runners cost nothing for a "
          "public repository; the limits are jobs at once, 6 hours a job and 256 jobs a dispatch."]
    used = used_table(L)
    L.append("")
    (HERE / "costs_s0.md").write_text("\n".join(L) + "\n")
    (HERE / "costs_s0.json").write_text(json.dumps(dict(
        year1={f"{k[0]}|{k[1]}": dict(h=v[0], lo=v[1], hi=v[2], run_hi=v[3], basis=v[4], links=links(v[3]))
               for k, v in Y1.items()},
        stages=res, summary=summary, wall=walls,
        assumptions=dict(jobs_at_once=JOBS_AT_ONCE, link_h=LINK_H, rate=RATE, job_setup_h=JOB_SETUP_H,
                         dispatch_gap_h=DISPATCH_GAP_H, max_packs=MAX_PACKS),
        used=used), indent=1) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
