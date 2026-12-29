"""PR 606's benchmark plan: CPU-hours a run for 1, 2, 3 and 5 years, per lab and arm, from the pilot's measured CPU.

Reads ``cpu606.json`` (``cpu606.py``: each run's CPU per simulated day, rebuilt from its own records, and the
aluminum tests by each day) and each run's memory log (the planners' decision counters). Year 1 is measured. Years
2-5 are projected run by run, on what a planner's decision costs:

* **a decision's CPU grows as a power of the aluminum tests so far**, c_dec(n) = c_end (n / n_end)^b. ``b`` is fitted
  on the automated lab's runs of that arm (30-day windows from day 121 with n >= 60: the window's CPU less the
  engine's own, which is ``random_uniform``'s CPU a day in that lab, over its aluminum decisions; least squares on
  logs with a free level per seed), since the conventional lab's first year never gets past n = 60. ``c_end`` and
  ``n_end`` are the run's own, over its last 60 days;
* the run keeps its last 60 days' decision rate, and its tests go on at its last 60 days' pace;
* a day costs the engine's CPU (``random_uniform``'s, in that lab) plus its decisions.

The random arms make no decisions; their CPU a day is fitted on the day's tests directly (days 181-365, 15-day bins).
``saasbo7`` ran in the conventional lab only, so it takes ``gpbo7_cal``'s exponent (both refit by NUTS, and both
search over draws of a fully Bayesian model), marked as borrowed.

Each total is also given at the ends of b's 90 % interval (a seed-cluster bootstrap). ``peak_day_h`` is the CPU of the
horizon's last simulated day: a pilot job stops only at a day's boundary, so a day longer than a job step can't run on
hosted runners as the code stands. ``low`` is the same projection with the exponent fitted on whole days' CPU against
tests (``b_day``), which mixes in year 1's ramp in decisions and so grows more slowly; it is a lower basis, not a
lower bound.

    python out/twin6/checks/pilot606/plan/cost_plan606.py      # -> cost_plan606.json, fig_cost_decision606.png
"""
import collections
import json
import lzma
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent / "results" / "runs"
END = 60
YEARS = (1, 2, 3, 5)
DECIDES = ("gpbo7", "gpbo7_cal", "gpbo7_score", "gpbo7_ei", "bofn7", "saasbo7")
BORROW = {"saasbo7": "gpbo7_cal"}


def load():
    cpu = json.loads((HERE / "cpu606.json").read_text())
    G = collections.defaultdict(dict)
    for name, v in cpu.items():
        lab, rest = name.split("_", 1)
        arm, s = rest.rsplit("_s", 1)
        L = [json.loads(x) for x in lzma.open(RUNS / name / f"{name}.mem.jsonl.xz", "rt").read().splitlines()
             if x.strip()]
        by = {int(round(r["day"])): r for r in L}
        dec = np.array([by[d]["counts"].get("flaime_al", {}).get("decisions", 0) for d in range(366)], float)
        G[(lab, arm)][int(s)] = dict(c=np.asarray(v["cpu_day_s"], float), n=np.asarray(v["tests"]["flaime_al"], float),
                                     dec=dec, total_s=v["cpu_total_s"])
    return G


def base_of(G):
    return {lab: float(np.mean([r["c"][181:].mean() for r in G[(lab, "random_uniform")].values()]))
            for lab in ("vertical", "conventional")}


def slope(groups):
    """Common slope of y on x with a free level per group."""
    xs, ys = [], []
    for x, y in groups:
        if len(x) >= 3:
            xs.append(x - x.mean())
            ys.append(y - y.mean())
    if not xs:
        return float("nan")
    x, y = np.concatenate(xs), np.concatenate(ys)
    return float((x * y).sum() / (x * x).sum())


def dec_points(r, base):
    out = []
    for a in range(121, 366, 30):
        b = min(a + 30, 366)
        D = r["dec"][b - 1] - r["dec"][a - 1]
        nn = r["n"][a:b].mean()
        cc = r["c"][a:b].sum() - base * (b - a)
        if D > 0 and nn >= 60 and cc > 0:
            out.append((np.log(nn), np.log(cc / D)))
    return out


def day_points(r):
    out = []
    for a in range(181, 366, 15):
        b = min(a + 15, 366)
        cc, nn = r["c"][a:b].mean(), r["n"][a:b].mean()
        if cc > 0 and nn >= 5:
            out.append((np.log(nn), np.log(cc)))
    return out


def fit(per, rng, boot=2000):
    arr = lambda pts: (np.array([p[0] for p in pts]), np.array([p[1] for p in pts]))
    b = slope([arr(p) for p in per.values()])
    ss = sorted(per)
    bs = [slope([arr(per[s]) for s in rng.choice(ss, size=len(ss), replace=True)]) for _ in range(boot)]
    bs = np.asarray([x for x in bs if np.isfinite(x)])
    lo, hi = np.quantile(bs, [0.05, 0.95]) if len(bs) else (float("nan"), float("nan"))
    return b, float(lo), float(hi)


def project(r, b, years, base, decides, cap=None):
    """CPU-hours of a run to ``years``, the last day's CPU-hours, the test pace and the tests at the end. With
    ``cap``, a decision's cost stops growing at ``cap`` rows (the capped-GP cut in the plan: a new method, not a
    saving)."""
    c, n, dec = r["c"], r["n"], r["dec"]
    y1 = r["total_s"]
    n_end = max(n[366 - END:].mean(), 1.0)
    pace = (n[365] - n[365 - END]) / END
    d = np.arange(366, 365 * years + 1)
    nd = n[365] + pace * (d - 365)
    n_last = n[365] + pace * 365 * (years - 1)
    if decides:
        D = dec[365] - dec[365 - END]
        rate = D / END
        c_dec = max((c[366 - END:].sum() - base * END) / max(D, 1.0), 0.0)
        per_day = lambda m: base + rate * c_dec * (m / n_end) ** b
    else:
        c_end = c[366 - END:].mean()
        per_day = lambda m: c_end * (m / n_end) ** b
    if cap is not None:
        nd = np.minimum(nd, float(cap))
        n_last = min(n_last, float(cap))
    extra = float(per_day(nd).sum()) if years > 1 else 0.0
    return (y1 + extra) / 3600.0, float(per_day(n_last)) / 3600.0, pace, n_last


def main():
    G = load()
    base = base_of(G)
    rng = np.random.default_rng(606)
    fits = {}
    for arm in DECIDES:
        per = {s: dec_points(r, base["vertical"]) for s, r in G.get(("vertical", arm), {}).items()}
        per = {s: p for s, p in per.items() if len(p) >= 3}
        if per:
            fits[arm] = fit(per, rng)
    for arm in BORROW:
        fits[arm] = fits[BORROW[arm]]
    out = dict(base_s_day=base, fits={a: dict(b=f[0], lo=f[1], hi=f[2]) for a, f in fits.items()}, arms={})
    for key in sorted(G):
        lab, arm = key
        seeds = G[key]
        decides = arm in DECIDES
        bd = fit({s: day_points(r) for s, r in seeds.items()}, rng)
        b, lo, hi = fits[arm] if decides else bd
        row = dict(lab=lab, arm=arm, seeds=len(seeds), basis="decisions" if decides else "days",
                   b=b, b_lo=lo, b_hi=hi, b_day=bd[0], borrowed=BORROW.get(arm))
        bb = base[lab]
        for Y in YEARS:
            P = [project(r, b, Y, bb, decides) for r in seeds.values()]
            row[f"y{Y}_h"] = float(np.mean([p[0] for p in P]))
            row[f"y{Y}_h_max"] = float(np.max([p[0] for p in P]))
            row[f"y{Y}_h_lo"] = float(np.mean([project(r, lo, Y, bb, decides)[0] for r in seeds.values()]))
            row[f"y{Y}_h_hi"] = float(np.mean([project(r, hi, Y, bb, decides)[0] for r in seeds.values()]))
            row[f"y{Y}_h_low_basis"] = float(np.mean([project(r, bd[0], Y, bb, decides)[0] for r in seeds.values()]))
            row[f"y{Y}_h_cap500"] = float(np.mean([project(r, b, Y, bb, decides, cap=500)[0] for r in seeds.values()]))
            row[f"y{Y}_peak_day_h"] = float(np.mean([p[1] for p in P]))
            row[f"y{Y}_peak_day_h_max"] = float(np.max([p[1] for p in P]))
            row[f"y{Y}_tests"] = float(np.mean([p[3] for p in P]))
        row["pace"] = float(np.mean([project(r, b, 1, bb, decides)[2] for r in seeds.values()]))
        out["arms"][f"{lab}|{arm}"] = row
        print(f"{lab:12s} {arm:16s} b {b:5.2f} [{lo:5.2f},{hi:5.2f}] (day fit {bd[0]:5.2f}) | y1 {row['y1_h']:6.1f} "
              f"y2 {row['y2_h']:8.1f} y3 {row['y3_h']:8.1f} [{row['y3_h_lo']:.0f}-{row['y3_h_hi']:.0f}] y5 "
              f"{row['y5_h']:9.1f} [{row['y5_h_lo']:.0f}-{row['y5_h_hi']:.0f}] | peak day y3 {row['y3_peak_day_h']:.2f} "
              f"(max {row['y3_peak_day_h_max']:.2f}) y5 {row['y5_peak_day_h']:.2f} h", flush=True)
    (HERE / "cost_plan606.json").write_text(json.dumps(out, indent=1))
    figure(G, base, fits, out)


def figure(G, base, fits, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.ticker
    COL = dict(zip(("gpbo7", "gpbo7_cal", "gpbo7_score", "gpbo7_ei", "bofn7", "saasbo7"),
                   ("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17")))
    INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.6))
    ax = axes[0]
    for arm in ("gpbo7_cal", "bofn7", "gpbo7", "gpbo7_score", "gpbo7_ei"):
        pts = [p for r in G[("vertical", arm)].values() for p in dec_points(r, base["vertical"])]
        x = np.exp([p[0] for p in pts])
        y = np.exp([p[1] for p in pts])
        ax.scatter(x, y, s=12, color=COL[arm], alpha=0.55, edgecolor="none")
        b = fits[arm][0]
        xx = np.linspace(60, 600, 50)
        k = np.exp(np.mean(np.log(y) - b * np.log(x)))
        ax.plot(xx, k * xx ** b, color=COL[arm], lw=2, label=f"{arm}  (b = {b:.2f})")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks([60, 100, 200, 300, 400, 600])
    ax.set_xticklabels(["60", "100", "200", "300", "400", "600"])
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_xlabel("aluminum tests so far (n)", fontsize=8, color=INK2)
    ax.set_ylabel("CPU seconds per planner decision (engine's own CPU removed)", fontsize=8, color=INK2)
    ax.set_title("Automated lab, year 1: a decision's CPU against the data\n(30-day windows, every seed; lines: "
                 "fitted power law)", fontsize=8.5, color=INK, loc="left")
    ax.legend(fontsize=7.5, frameon=False, loc="upper left")
    ax = axes[1]
    yrs = np.array(YEARS)
    for arm in ("gpbo7_cal", "bofn7", "gpbo7", "gpbo7_score", "gpbo7_ei"):
        r = out["arms"][f"vertical|{arm}"]
        m = np.array([r[f"y{Y}_h"] for Y in YEARS])
        lo = np.array([r[f"y{Y}_h_lo"] for Y in YEARS])
        hi = np.array([r[f"y{Y}_h_hi"] for Y in YEARS])
        ax.plot(yrs, m, color=COL[arm], lw=2, marker="o", ms=5, label=arm)
        ax.fill_between(yrs, lo, hi, color=COL[arm], alpha=0.15, lw=0)
    ax.set_yscale("log")
    ax.set_xticks(yrs)
    ax.set_xlabel("horizon, years (year 1 measured; later years projected)", fontsize=8, color=INK2)
    ax.set_ylabel("CPU-hours a run (mean over seeds)", fontsize=8, color=INK2)
    ax.set_title("Automated lab: CPU-hours a run by horizon\n(band: the exponent's 90 % interval)", fontsize=8.5,
                 color=INK, loc="left")
    ax.legend(fontsize=7.5, frameon=False, loc="upper left")
    for a in axes:
        a.spines[["top", "right"]].set_visible(False)
        for s in ("left", "bottom"):
            a.spines[s].set_color(INK2)
        a.tick_params(colors=INK2, labelsize=8)
        a.grid(color=GRID, lw=0.8)
        a.set_axisbelow(True)
    fig.suptitle("PR 606 pilot (simulated): what the planners' computing costs", fontsize=9, color=INK2, x=0.01,
                 ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(HERE / "fig_cost_decision606.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
