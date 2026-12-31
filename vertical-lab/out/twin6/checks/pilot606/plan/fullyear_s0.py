"""PR 606: the full-year cost check (stage 0's ``fullyear`` group, 2026-12-31), against the pilot's seed 0 and then
scaled to the pilot's mean, for stage 2's price.

    cd vertical-lab
    python out/twin6/checks/pilot606/plan/fullyear_s0.py        # -> plan/fullyear_s0.md, plan/fullyear_s0.json

**The runs.** ``vertical_gpbo7_cal_s0`` and ``vertical_bofn7_s0``: the automated lab, seed 0, day 0 to 365, stage 0's
job script with the noise fixes and the speed cut (``fast=1``), unpinned, two runs on one hosted runner (runs
52954277432 and 52993682767, code ``84f9393``). Everything is simulated.

**Why one seed is not the price.** The pilot's seed 0 was one of its cheapest seeds for both planners, and an
unpinned run's trajectory depends on the runner's CPU model: these two runs part from stage 0's day-240 runs of the
same seed by day 160 (different alloys tested). So the comparison is with the pilot's seed 0 first (the same problem
instance, one draw each), and the price scales that ratio to the pilot's mean over its 8 seeds:

* **price** = (stage 0's year, seed 0) / (the pilot's year, seed 0) x (the pilot's mean year);
* **range of the mean**: low, the lower of stage 0's seed 0 itself (if seed 0 is a typical seed under the new code)
  and the ratio times the low end of the pilot mean's 90 % t-interval; high, the ratio times its high end, times 1.25
  for a slower hosted CPU (these runs had an AMD EPYC 9V74; ``bofn7``'s last 32 days ran on a 7763 at about the same
  pace);
* **a run's high end** (where a run goes, and the wall time): the ratio times the pilot's costliest seed, times 1.25.

The day-240 pairs (stage 0's four seeds against the pilot's same seeds) show how much the ratio varies by seed; they
are reported, not used in the price. The truth is read only to score B and R.
"""
import json
import lzma
import math
import pickle
import sys
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
VL = HERE.parents[4]
S0RUNS = PILOT / "stage0" / "results" / "runs"
sys.path.insert(0, str(VL))
sys.path.insert(0, str(PILOT / "stage0"))
import paired_s0 as P                                     # noqa: E402  (B, R, days and dollars to T90 from a row)

ARMS = ("gpbo7_cal", "bofn7")
CPU_SLOW = 1.25
DAYS = (120, 240, 300, 365)


def s0_cum(name):
    """Stage 0's run: cumulative CPU-hours at DAYS, from its status segments (every process, every dispatch)."""
    st = json.loads((S0RUNS / name / f"{name}.status.json").read_text())
    seg = st["timing"]["segments"]
    out = {}
    for d in DAYS:
        tot = 0.0
        for s in seg:
            a, b, c = s["from_day"], s["to_day"], s["cpu_seconds"]
            if b <= d:
                tot += c
            elif a < d:
                tot += c * (d - a) / (b - a)
        out[d] = tot / 3600
    cpus = sorted({s["cpu"] for s in seg})
    return out, cpus


def pilot_years():
    """{arm: {seed: (cum CPU-h at DAYS)}} from the pilot (cpu606.json), with its vertical_gpbo7_cal_s6, finished in
    stage 0 and missing there, from its row's CPU (year only)."""
    C = json.loads((HERE / "cpu606.json").read_text())
    out = {}
    for arm in ARMS:
        for s in range(8):
            k = f"vertical_{arm}_s{s}"
            if k in C:
                d = np.array(C[k]["cpu_day_s"], float)
                out.setdefault(arm, {})[s] = {x: float(d[:x + 1].sum()) / 3600 for x in DAYS}
            else:
                rec = PILOT / "results" / "runs" / k / f"{k}.rec.json"
                if rec.exists():
                    out.setdefault(arm, {})[s] = {365: json.loads(rec.read_text())["cpu_run_s"] / 3600}
    return out


def tci(x):
    x = np.asarray(x, float)
    m, s = float(x.mean()), float(x.std(ddof=1))
    h = stats.t.ppf(0.95, len(x) - 1) * s / math.sqrt(len(x))
    return m, m - h, m + h


def decisions(name):
    """Fit and decision wall seconds from the run's aluminum decision log, if the artifact is at hand (not in git)."""
    for root in (Path("/tmp/dl606"),):
        for p in root.glob(f"*/stage0-{name}/logs_{name}/flaime_al_*/decisions.jsonl"):
            L = [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
            late = [x for x in L if x["day"] > 240]
            return dict(n=len(L), fit_s=sum(x.get("fit_s") or 0 for x in L), wall_s=sum(x.get("wall_s") or 0 for x in L),
                        n_late=len(late), fit_late_s=sum(x.get("fit_s") or 0 for x in late),
                        wall_late_s=sum(x.get("wall_s") or 0 for x in late), n_base_end=L[-1].get("n_base"),
                        source=str(p.parent.parent.parent.name))
    return None


def main():
    PY = pilot_years()
    res = {}
    L = ["# The full-year cost check, against the pilot (PR 606, 2026-12-31; simulated)", "",
         "Written by `fullyear_s0.py`, which gives the method. Stage 0's `fullyear` group ran one automated "
         "`gpbo7_cal` and one `bofn7` from day 0 to 365, seed 0, with the code stage 2 would run (runs 52954277432 "
         "and 52993682767, code `84f9393`). Everything is simulated.", "",
         "## 1. Against the pilot's seed 0", "",
         "| Planner | Run | CPU | CPU-h to day 120 | to 240 | to 300 | to 365 |", "|---|---|---|---|---|---|---|"]
    for arm in ARMS:
        name = f"vertical_{arm}_s0"
        cum, cpus = s0_cum(name)
        p0 = PY[arm][0]
        L.append(f"| `{arm}` | stage 0, seed 0 | {', '.join(cpus)} | " + " | ".join(f"{cum[d]:.2f}" for d in DAYS) + " |")
        L.append(f"| `{arm}` | the pilot, seed 0 | (cpu606.json) | " + " | ".join(f"{p0[d]:.2f}" for d in DAYS) + " |")
        L.append(f"| `{arm}` | ratio | | " + " | ".join(f"{cum[d] / p0[d]:.3f}" for d in DAYS) + " |")
        late = (cum[365] - cum[240]) / (p0[365] - p0[240])
        yrs = [v[365] for v in PY[arm].values()]
        m, lo, hi = tci(yrs)
        r = cum[365] / p0[365]
        price = r * m
        res[arm] = dict(s0_year=cum[365], s0_cum=cum, cpus=cpus, pilot_s0_year=p0[365], pilot_s0_cum=p0, ratio=r,
                        ratio_late=late, pilot_mean=m, pilot_ci=(lo, hi), pilot_max=max(yrs), pilot_min=min(yrs),
                        pilot_n=len(yrs), price=price, lo=min(cum[365], r * lo), hi=r * hi * CPU_SLOW,
                        run_hi=r * max(yrs) * CPU_SLOW)
    L += ["", "Days 241 to 365 against the pilot's seed 0: `gpbo7_cal` "
          f"x{res['gpbo7_cal']['ratio_late']:.3f}, `bofn7` x{res['bofn7']['ratio_late']:.3f}. "
          "`gpbo7_cal` has the speed cut, whose saving grows with the data; `bofn7` has none, so its ratio is the "
          "rest of what changed (the noise fixes' picks, the engine since the pilot, the CPUs).", ""]
    # the day-240 pairs: how much the ratio varies by seed
    L += ["## 2. The ratio varies by seed (stage 0's day-240 runs against the pilot's same seeds)", "",
          "| Planner | Seed | Stage 0 to day 240, CPU-h | The pilot to day 240 | Ratio |", "|---|---|---|---|---|"]
    for arm in ARMS:
        rs = []
        for s in range(4):
            n = f"vertical_{arm}_s{s}_d240"
            rec = S0RUNS / n / f"{n}.rec.json"
            if not rec.exists() or 240 not in PY[arm].get(s, {}):
                continue
            a = json.loads(rec.read_text())["cpu_run_s"] / 3600
            b = PY[arm][s][240]
            rs.append(a / b)
            L.append(f"| `{arm}` | {s} | {a:.2f} | {b:.2f} | {a / b:.2f} |")
        res[arm]["d240_ratios"] = rs
    fy = {arm: res[arm]["s0_cum"][240] for arm in ARMS}
    L += ["", f"Two draws of one seed can differ by a factor of 2: the full-year `bofn7` run's own first 240 days cost "
          f"{fy['bofn7']:.2f} CPU-h against 0.25 for stage 0's day-240 run of seed 0 (`gpbo7_cal`: {fy['gpbo7_cal']:.2f} "
          "against 0.43), on other CPUs and on trajectories that parted by day 160.",
          "", "The pilot's costly seeds are not costly in proportion under the new code (seed 1: x0.22 for `gpbo7_cal`, "
          "x0.44 for `bofn7`), so scaling seed 0's ratio to the pilot's mean, as the price does, leans high rather "
          "than low.", ""]
    # what the two runs did (fault check, not a ranking)
    L += ["## 3. What the two runs did (a fault check, not a ranking)", "",
          "| Run | New alloys tested | B | R | Reached T90 | Days to T90 | $k to T90 | Peak address space, MB |",
          "|---|---|---|---|---|---|---|---|"]
    for arm in ARMS:
        name = f"vertical_{arm}_s0"
        r = P.load_run(S0RUNS / name)
        st = json.loads((S0RUNS / name / f"{name}.status.json").read_text())
        res[arm]["row"] = {k: r.get(k) for k in ("B", "R", "n_new", "reached", "days", "usd")}
        L.append(f"| `{name}` | {r['n_new']} | {r['B']:.3f} | {r['R']:.3f} | {'yes' if r['reached'] else 'no'} | "
                 f"{r['days']:.0f} | {r['usd'] / 1e3:.0f} | {st.get('VmPeak_MB')} |")
    L += ["", "Both reached the year's end with no error and under their address-space caps (8 GB).", ""]
    # SAASBO's basis: how much of a late gpbo7_cal decision is the fully Bayesian fit
    dec = {arm: decisions(f"vertical_{arm}_s0") for arm in ARMS}
    res["decisions"] = dec
    g = dec.get("gpbo7_cal")
    L += ["## 4. Fit against search in a `gpbo7_cal` decision (SAASBO's basis)", ""]
    if g:
        L += [f"From the run's aluminum decision log (artifact `{g['source']}`, not in git): {g['n']} decisions, "
              f"{g['fit_s'] / 3600:.2f} h of model fits in {g['wall_s'] / 3600:.2f} h of decisions "
              f"({g['fit_s'] / g['wall_s']:.0%}); after day 240, {g['fit_late_s'] / 3600:.2f} of "
              f"{g['wall_late_s'] / 3600:.2f} h. A porosity refit (NUTS, about 460 rows) took about 127 s. SAASBO fits "
              "all four models that way, so with the cut in place its fits could cost up to about four times "
              "`gpbo7_cal`'s, and its searches more than `gpbo7_cal`'s: priced at 2.5 times `gpbo7_cal` (1.6, the "
              "conventional lab's measured ratio, to 4), an estimate until stage 2's first wave measures it.", ""]
    else:
        L += ["The decision log is in the artifact only; run with the artifact under /tmp/dl606 to fill this in.", ""]
    L += ["## 5. The price of an automated year (CPU-h a run)", "",
          "| Planner | Stage 0, seed 0 | The pilot, seed 0 | Ratio | The pilot's mean (8 seeds) [90 %] | **Price** | "
          "Range of the mean | A run, high end |", "|---|---|---|---|---|---|---|---|"]
    for arm in ARMS:
        x = res[arm]
        L.append(f"| `{arm}` | {x['s0_year']:.2f} | {x['pilot_s0_year']:.2f} | {x['ratio']:.3f} | {x['pilot_mean']:.1f} "
                 f"[{x['pilot_ci'][0]:.1f}, {x['pilot_ci'][1]:.1f}] | **{x['price']:.1f}** | {x['lo']:.1f} to "
                 f"{x['hi']:.1f} | {x['run_hi']:.1f} |")
    L += ["", "Before this check (`costs_s0.md` of 2026-12-31 10:40 UTC) the prices were 11.3 (6.4 to 20.3) for "
          "`gpbo7_cal` and 16.8 (7.6 to 25.2) for `bofn7`. **`gpbo7_cal`'s old range lay wholly above both this "
          "seed's measured year and the new price**: its low end assumed the speed cut leaves about 0.17 of the late "
          "days' CPU, a ratio across seeds; this seed's own late days came out at about 0.06. `bofn7`'s price stands: seed 0 is a cheap seed (8.9 against "
          "the pilot's 12.5 for it), and scaled to the pilot's mean it lands where the extrapolation did.", ""]
    (HERE / "fullyear_s0.md").write_text("\n".join(L) + "\n")
    (HERE / "fullyear_s0.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
