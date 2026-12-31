"""PR 606 stage 0 (decision 10, second half, 2026-12-31): the milder "wrong" CALPHAD screen, chosen without
running any planner. Requested by Claude Code in the PR thread (a comment written for Sterling), not decided by
him; he can still change it (the plan's section 11, item 10).

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/arms/wrong_s0.py sample [N=5000] [seeds=0-7] [jobs=4]   # -> wrong_s0_arrays.npz
    python out/twin6/checks/pilot606/stage0/arms/wrong_s0.py report                               # -> wrong_s0.json, .md
    python out/twin6/checks/pilot606/stage0/arms/wrong_s0.py msnt          # the MS&T level's screen -> wrong_s0_msnt.json

``sample`` draws the same designs as ``screen_s0.py`` (``N`` uniform draws from ``acqopt.Domain`` per seed and
campaign, the same generator) and records, for each, its true utility (``oracle606.u_design``, one atomizer draw), its
composition, and the gate quantities of the truth (``arms_s0.true_gates``) and of the pilot's node
(``arms_s0.pilot_node``). ``report`` measures each screen on them: the share of each seed's truly top-decile designs
it passes (the best tenth of the designs with a positive true utility, at least 10), of every positive design and of
the whole sample, the best true utility it passes as a share of the sample's best, and how much of what it passes the
truth's own crack gate fails (the screen's errors in the other direction). It chooses the milder wrong screen's one
number per alloy from these samples alone (no planner runs): the screen is the truth's crack-gate quantities plus
``c`` times the pilot's node's error in them (``arms_s0.wrong_gates``, a database ``c`` times as wrong as the open
one), and ``c`` is the value on a grid of 0.01 from 1 to 30 whose mean share over seeds 0-7 of the truly top-decile
designs passed is closest to one half (``half_s0.py``'s rule). ``msnt`` measures the MS&T level's screen the same
way, for comparison.

The truth is read here only to score designs and to make the experimenter's counterfactual screens, as in
``screen_s0.py`` and ``half_s0.py``. Everything is simulated.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json                 # noqa: E402
import sys                  # noqa: E402
import time                 # noqa: E402
from concurrent.futures import ProcessPoolExecutor   # noqa: E402
from pathlib import Path    # noqa: E402

import numpy as np          # noqa: E402

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[5]                                   # vertical-lab
sys.path.insert(0, str(LAB))
sys.path.insert(0, str(LAB / "out" / "twin6" / "checks" / "pilot606" / "oracle"))
KEYS = ("flaime_al", "onr_cu")
ARRAYS = HERE / "wrong_s0_arrays.npz"


def sample_one(args):
    """One seed and campaign: the same draws as ``screen_s0.one``."""
    seed, key, n = args
    from twin import bench6 as B6        # noqa: F401  (the engine's imports, as the runs have them)
    from twin import spaces as SP
    from twin.opt import acqopt as AO
    from twin.opt import arms_s0
    import oracle606
    arms_s0.set_screen("pilot")
    t0, c0 = time.time(), time.process_time()
    camp = oracle606.camp_of(key, seed)
    sp = SP.SPACES[key]
    dom = AO.Domain(sp)
    rng = np.random.default_rng([int(seed), 606, 7, KEYS.index(key)])     # screen_s0.one's generator
    Z = dom.sample_uniform(n, rng)
    designs = [dom.to_design(z) for z in Z]
    u = np.array([oracle606.u_design(camp, d, k=1) for d in designs])
    comps = [sp.composition(d) for d in designs]
    els = [e for e in sp.elements]
    W = np.array([[float(c.get(e, 0.0)) for e in els] for c in comps])
    tr = [arms_s0.true_gates(key, c) for c in comps]
    pl = [arms_s0.pilot_node(key, seed, c) for c in comps]
    from twin import policies as P1
    from twin import usgs
    if key == "flaime_al":
        mineral = np.array([not (usgs.mineral_burden(c)["mbs_lin"] > 0.174
                                 or usgs.mineral_burden(c)["cmdri_log"] > 1.5 * P1._ref_cmdri()) for c in comps])
    else:
        mineral = np.ones(len(comps), bool)
    out = dict(u=u, W=W, mineral=mineral)
    for q in tr[0]:
        out[f"true_{q}"] = np.array([t[q] for t in tr], float)
    for q in ("liquidus_C", "freezing_range_K", "kou_K", "beta_900"):
        if q in pl[0]:
            out[f"pilot_{q}"] = np.array([p[q] for p in pl], float)
    return seed, key, els, out, round(time.process_time() - c0, 1), round(time.time() - t0, 1)


def sample(argv):
    kv = dict(a.split("=", 1) for a in argv if "=" in a)
    n = int(kv.get("N", 5000))
    a, _, b = kv.get("seeds", "0-7").partition("-")
    seeds = range(int(a), int(b or a) + 1)
    jobs = int(kv.get("jobs", 4))
    tasks = [(s, k, n) for s in seeds for k in KEYS]
    save, cpu = {}, {}
    with ProcessPoolExecutor(jobs) as ex:
        for seed, key, els, out, c, w in ex.map(sample_one, tasks):
            for q, v in out.items():
                save[f"s{seed}_{key}_{q}"] = v
            save[f"{key}_elements"] = np.array(els)
            cpu[f"s{seed}_{key}"] = c
            print(f"seed {seed} {key}: {c} CPU s, {w} s", flush=True)
    np.savez_compressed(kv.get("out", ARRAYS), **save)
    (HERE / "wrong_s0_sample_cpu.json").write_text(json.dumps(dict(n=n, cpu_s=cpu, total_cpu_h=round(
        sum(cpu.values()) / 3600, 3)), indent=1))


GRID = np.round(np.arange(1.0, 30.0 + 1e-9, 0.01), 2)
AL_KOU_GATE, CU_FR_GATE, CU_BETA_GATE = 250.0 / 1.3, 110.0, 0.3
HALF = {"flaime_al": 4.77, "onr_cu": 2.00}             # arms_s0.HALF (half_s0.md)
SEEDS = range(8)


def _top(u):
    """Each seed's truly top-decile designs: the best tenth of those with a positive true utility, at least 10
    (half_s0.py's rule)."""
    pos = np.flatnonzero(u > 0)
    n_top = max(10, int(np.ceil(0.1 * len(pos))))
    return pos[np.argsort(-u[pos])][:n_top], pos


def node_passes(z, s, key, screen, c=None):
    """The node's own gates (``policies.Tiered.passes`` without the mineral and limit gates, as half_s0.py and
    screen_s0.py measure them) under a screen, from the samples."""
    g = lambda q: z[f"s{s}_{key}_{q}"]                                   # noqa: E731
    if key == "flaime_al":
        kt, kp = g("true_kou_K"), g("pilot_kou_K")
        q = dict(right=lambda: kt, pilot=lambda: kp, half=lambda: HALF[key] * kt,
                 wrong=lambda: np.maximum(kt + c * (kp - kt), 0.0),
                 wrong_extreme=lambda: np.maximum(2.0 * AL_KOU_GATE - kt, 0.0))[screen]()
        liq = g("true_liquidus_C") if screen == "right" else g("pilot_liquidus_C")
        return (q < AL_KOU_GATE) & (liq < 900)
    ft, fp, bt, bp = g("true_freezing_range_K"), g("pilot_freezing_range_K"), g("true_beta_900"), g("pilot_beta_900")
    f, b = dict(right=lambda: (ft, bt), pilot=lambda: (fp, bp),
                half=lambda: (HALF[key] * ft, np.minimum(HALF[key] * bt, 1.0)),
                wrong=lambda: (np.maximum(ft + c * (fp - ft), 0.0), np.clip(bt + c * (bp - bt), 0.0, 1.0)),
                wrong_extreme=lambda: (np.maximum(2.0 * CU_FR_GATE - ft, 0.0),
                                       np.clip(2.0 * CU_BETA_GATE - bt, 0.0, 1.0)))[screen]()
    liq = g("true_liquidus_C") if screen == "right" else g("pilot_liquidus_C")
    return (liq <= 1250) & (f < CU_FR_GATE) & (b < CU_BETA_GATE)


def measures(z, s, key, screen, c=None):
    u = z[f"s{s}_{key}_u"]
    top, pos = _top(u)
    p = node_passes(z, s, key, screen, c)
    best_pass = float(u[p].max()) if p.any() else 0.0
    crack = ~node_passes_crack_truth(z, s, key)
    return dict(top=float(p[top].mean()), positive=float(p[pos].mean()), sample=float(p.mean()),
                best=best_pass / float(u.max()), cracks=float(crack[p].mean()) if p.any() else float("nan"))


def node_passes_crack_truth(z, s, key):
    """The truth's own crack gate (its gate quantities against the funnel's thresholds; no liquidus)."""
    g = lambda q: z[f"s{s}_{key}_{q}"]                                   # noqa: E731
    if key == "flaime_al":
        return g("true_kou_K") < AL_KOU_GATE
    return (g("true_freezing_range_K") < CU_FR_GATE) & (g("true_beta_900") < CU_BETA_GATE)


def report(argv):
    z = np.load(ARRAYS)
    out = dict(grid=[float(GRID[0]), float(GRID[-1]), 0.01], seeds=list(SEEDS), factors={}, screens={})
    for key in KEYS:
        share = np.array([[measures(z, s, key, "wrong", c)["top"] for s in SEEDS] for c in GRID])
        i = int(np.argmin(np.abs(share.mean(axis=1) - 0.5)))
        out["factors"][key] = float(GRID[i])
        out["screens"][key] = {}
        for scr in ("right", "pilot", "half", "wrong", "wrong_extreme"):
            c = GRID[i] if scr == "wrong" else None
            per = [measures(z, s, key, scr, c) for s in SEEDS]
            out["screens"][key][scr] = dict(
                per_seed_top=[round(m["top"], 3) for m in per],
                **{k: round(float(np.nanmean([m[k] for m in per])), 3) for k in per[0]},
                best_min=round(float(min(m["best"] for m in per)), 3))
    (HERE / "wrong_s0.json").write_text(json.dumps(out, indent=1))
    names = dict(right="right (the truth's own)", pilot="the pilot's node", half="half (x %s)",
                 wrong="wrong, new default (errors x %s)", wrong_extreme="wrong_extreme (the old wrong: reflected)")
    md = ["# The milder wrong screen, chosen without running any planner (simulated)\n",
          "Written by `wrong_s0.py report` from `wrong_s0.py sample`'s draws (5,000 uniform designs a seed in the "
          "planners' limits, seeds 0-7, the same generator as `screen_s0.py`; the arrays are not kept in git: "
          "`wrong_s0.py sample` remakes them in about 4 minutes, 0.06 CPU-h). The truth is read only to score "
          "designs and to make the experimenter's counterfactual screens.\n",
          "Columns: the share of each seed's truly top-decile designs the node passes (mean, then each seed); of all "
          "designs with a positive true utility; of the whole sample; the best true utility it passes as a share of "
          "the sample's best (mean, worst seed); and the share of what it passes that the truth's own crack gate fails "
          "(its quantities against the same thresholds), the screen's errors in the other direction.\n"]
    for key in KEYS:
        md += [f"\n## {key}: factor {out['factors'][key]:g}\n",
               "| Screen | Top decile passed | Per seed | Positive passed | Sample passed | Best passed / best "
               "(worst seed) | Passed that truly fail the crack gate |", "|---|---|---|---|---|---|---|"]
        for scr, m in out["screens"][key].items():
            nm = names[scr] % (HALF[key] if scr == "half" else out["factors"][key]) if "%s" in names[scr] \
                else names[scr]
            md.append(f"| {nm} | {m['top']:.2f} | {', '.join(f'{x:.2f}' for x in m['per_seed_top'])} | "
                      f"{m['positive']:.2f} | {m['sample']:.2f} | {m['best']:.2f} ({m['best_min']:.2f}) | "
                      f"{m['cracks']:.2f} |")
    ms = HERE / "wrong_s0_msnt.json"
    if ms.exists():
        m = json.loads(ms.read_text())
        md += ["\n## The MS&T level's screen, for comparison (`wrong_s0.py msnt`)\n",
               "The level's screen passes a composition whose freezing-range index is at most 0.25; kappa is how much "
               "the nucleant suppresses cracking, which the screen can't see. 400,000 uniform designs of the level's "
               "problem; the same measures.\n",
               "| kappa | Top decile passed | Positive passed | Best passed / best |", "|---|---|---|---|"]
        md += [f"| {k} | {v['top']:.3f} | {v['positive']:.3f} | {v['best']:.3f} |" for k, v in m.items()]
        md += ["\nSo at kappa = 1 the MS&T screen fails essentially all of the truly top-decile designs, not about "
               "half: what it keeps is far from the best region, and the best design it passes reaches about 69 % "
               "of the best. Even at kappa = 0 its threshold (0.25, against the truth's crack midpoint 0.38) passes "
               "only 37 % of the top decile. The plan's line \"failing about half of the truly best designs, as "
               "kappa = 1 does\" was wrong on that point. The twin's new `wrong` fails about half, and the best design it "
               "passes is 94-98 % of the sample's best on average (91 % at the worst seed); `wrong_extreme` fails all of them and passes nothing of value, harsher "
               "than kappa = 1 on what is left."]
    (HERE / "wrong_s0.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


def msnt(argv):
    """The MS&T level's screen (f <= F_SAFE = 0.25) on the same measures, kappa 0, 0.5 and 1: 400,000 uniform
    designs of the level's problem (``msnt/src/bofn-prelim/bofn_alloy.py``), torch seed 1."""
    import torch
    sys.path.insert(0, str(HERE.parents[1] / "msnt" / "src" / "bofn-prelim"))
    import bofn_alloy as B
    torch.manual_seed(1)
    rows = {}
    for kappa in (0.0, 0.5, 1.0):
        t = B.AlloyTruth(kappa)
        x = torch.rand(400_000, B.D)
        y, f = t.objective(x), t.full(x)["f"]
        pos = y > 0
        yp, fp = y[pos], f[pos]
        top = torch.argsort(-yp)[:max(10, int(0.1 * int(pos.sum())))]
        ok = fp <= 0.25
        rows[str(kappa)] = dict(top=round(float(ok[top].float().mean()), 3),
                                positive=round(float(ok.float().mean()), 3),
                                best=round(float(yp[ok].max() / yp.max()), 3))
    (HERE / "wrong_s0_msnt.json").write_text(json.dumps(rows, indent=1))
    print(json.dumps(rows, indent=1))


if __name__ == "__main__":
    if sys.argv[1:2] == ["msnt"]:
        msnt(sys.argv[2:])
        raise SystemExit(0)
    if sys.argv[1:2] == ["sample"]:
        sample(sys.argv[2:])
    elif sys.argv[1:2] == ["report"]:
        report(sys.argv[2:])
    else:
        raise SystemExit(__doc__)
