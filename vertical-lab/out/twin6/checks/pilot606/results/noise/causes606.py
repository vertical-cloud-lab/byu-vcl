"""PR 606 pilot, part 2: how noise reaches the recommendation. The measurement's errors, and the causes of the
recommendations that fail.

    cd vertical-lab
    python out/twin6/checks/pilot606/results/noise/causes606.py     # -> causes606.json, causes606.md

Reads the committed runs (``results/runs/``: each run's ``rec.json`` and the tested designs of its trace). The truth
(each part's true density, cracks and utility, ``Campaign.demonstrated``; each cube's true porosity and cracks) is read
only to score and to classify, never by a rule under test.

**The measurement** (``campaign._soundness``): each build prints nine cubes, the first at the design's settings (the
tensile bars are cut there, ``bars_at`` 0) and eight at settings perturbed around them. Each cube's density is the
lower of an Archimedes and a section reading; its crack density is read off one polished section and reported as 0
below 0.02 mm/mm^2. ``bo7.data_al`` gives the models the bars cube only. The lab's pass needs density >= 0.995, crack
density < 0.05, and the measured strength and ductility (``policies.al_obs_utility``).

**A failed recommendation** is one whose alloy's tested parts all have true utility 0 (R = 0). Each is classified:

* **what fails in truth**: density (true density < 0.995), cracks (true crack density >= 0.05), both, or neither
  (strength or ductility at a desirability of 0);
* **why it was recommended**:
  - *measured pass*: the lab's own reading of at least one tested build passed it (observed utility > 0) though the
    part fails in truth: a measurement error. Split by the reading that was wrong (cracks read under 0.05, density read
    at or over 0.995) and by whether the mean of the build's nine crack readings (V2's statistic) would have read cracks;
  - *measured fail*: every tested build read as failing, and the models still ranked it first: a model error.

Everything is simulated."""
import json
import lzma
import math
import os
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent / "runs"
DENSE, CRACK = 0.995, 0.05
KEY = "flaime_al"
REC_DAYS = (120, 150, 180, 210, 240, 270, 300, 330, 365)


def designs(name):
    t = json.load(lzma.open(RUNS / name / f"{name}.trace_tested.json.xz", "rt"))
    return {int(D["id"]): D for D in t["campaigns"][KEY]["designs"]}


def tested(D, day=1e9):
    """The design's tested builds by ``day``: each with its test, the lab's observed utility and the truth of its
    part, paired in time order (``rescore606.view_at``'s pairing, checked there against the recorded top five)."""
    tests = sorted(D.get("tests", []), key=lambda t: t["t_d"])
    tb = sorted((B for B in D.get("builds", []) if B.get("tested")), key=lambda B: B["t_d"])
    tru = sorted(D.get("true", []), key=lambda t: t["t_d"])
    obs = list(D.get("obs", []))
    out = []
    for k, (B, t) in enumerate(zip(tb, tests)):
        if t["t_d"] > day + 1e-9:
            continue
        out.append(dict(B=B, test=t, true=tru[k] if k < len(tru) else None, obs=obs[k] if k < len(obs) else None))
    return out


def cube_stats(names):
    """Every cube of every aluminum build: the measured density and crack density against the truth."""
    rows = []
    for name in names:
        for D in designs(name).values():
            for B in D.get("builds", []):
                for i, (m, t) in enumerate(zip(B.get("all_meas") or [], B.get("all_true") or [])):
                    if None in m or None in t:
                        continue
                    rows.append((name, int(D["id"]), int(B["id"]), i, float(m[0]), float(m[1]), 1.0 - float(t[0]),
                                 float(t[1])))
    return rows


def measurement(rows):
    """The measurement's errors against the truth, by cube."""
    a = np.array([r[4:] for r in rows])
    md, mc, td, tc = a[:, 0], a[:, 1], a[:, 2], a[:, 3]
    bars = np.array([r[3] == 0 for r in rows])
    out = dict(n_cubes=int(len(a)), n_builds=len({(r[0], r[2]) for r in rows}))
    err = md - td
    out["density"] = dict(bias=float(err.mean()), sd=float(err.std()), bias_bars=float(err[bars].mean()),
                          sd_bars=float(err[bars].std()))
    # scatter by the true porosity: does a more porous part read with more scatter?
    por = 1.0 - td
    bins = [0, 0.002, 0.005, 0.01, 0.02, 0.05, 1.0]
    out["density_by_porosity"] = []
    for lo, hi in zip(bins[:-1], bins[1:]):
        k = (por >= lo) & (por < hi)
        if k.sum() > 10:
            out["density_by_porosity"].append(dict(lo=lo, hi=hi, n=int(k.sum()), bias=float(err[k].mean()),
                                                   sd=float(err[k].std()),
                                                   false_pass=float(((md >= DENSE) & (td < DENSE))[k].mean()),
                                                   false_fail=float(((md < DENSE) & (td >= DENSE))[k].mean())))
    cb = [0, 1e-9, 0.02, 0.05, 0.08, 0.12, 0.2, 10.0]
    out["crack_by_true"] = []
    for lo, hi in zip(cb[:-1], cb[1:]):
        k = (tc >= lo) & (tc < hi) if lo > 0 else (tc <= 1e-9)
        if k.sum() > 10:
            lg = np.log(mc[k] + 0.01) - np.log(tc[k] + 0.01)
            out["crack_by_true"].append(dict(lo=lo, hi=hi, n=int(k.sum()), read_zero=float((mc[k] == 0).mean()),
                                             read_pass=float((mc[k] < CRACK).mean()),
                                             log_err_mean=float(lg.mean()), log_err_sd=float(lg.std())))
    out["crack"] = dict(false_pass=float(((mc < CRACK) & (tc >= CRACK)).sum() / max((tc >= CRACK).sum(), 1)),
                        false_fail=float(((mc >= CRACK) & (tc < CRACK)).sum() / max((tc < CRACK).sum(), 1)),
                        read_zero_when_cracked=float(((mc == 0) & (tc >= CRACK)).sum() / max((tc >= CRACK).sum(), 1)))
    # within a build: does the truth vary from cube to cube, or is the spread the measurement's?
    by_b = {}
    for r in rows:
        by_b.setdefault((r[0], r[2]), []).append(r)
    sd_tc, sd_mc, sd_td, sd_md = [], [], [], []
    for v in by_b.values():
        if len(v) == 9:
            x = np.array([r[4:] for r in v])
            sd_tc.append(np.std(np.log(x[:, 3] + 0.01)))
            sd_mc.append(np.std(np.log(x[:, 1] + 0.01)))
            sd_td.append(np.std(np.log(np.maximum(1 - x[:, 2], 1e-4))))
            sd_md.append(np.std(np.log(np.maximum(1 - x[:, 0], 1e-4))))
    out["within_build_sd"] = dict(n=len(sd_tc), log_crack_true=float(np.median(sd_tc)),
                                  log_crack_measured=float(np.median(sd_mc)), log_por_true=float(np.median(sd_td)),
                                  log_por_measured=float(np.median(sd_md)))
    # the nine cubes' verdict against the bars cube's: crack-free by the mean of the nine log readings
    agree = dict(bars_pass_true_fail=0, nine_catch=0, bars_fail_true_pass=0, nine_clear=0, n_true_fail=0,
                 n_true_pass=0)
    for v in by_b.values():
        if len(v) != 9:
            continue
        x = np.array([r[4:] for r in sorted(v, key=lambda r: r[3])])
        tc0, mc0 = x[0, 3], x[0, 1]
        nine = math.exp(np.mean(np.log(x[:, 1] + 0.01))) - 0.01
        if tc0 >= CRACK:
            agree["n_true_fail"] += 1
            if mc0 < CRACK:
                agree["bars_pass_true_fail"] += 1
                agree["nine_catch"] += int(nine >= CRACK)
        else:
            agree["n_true_pass"] += 1
            if mc0 >= CRACK:
                agree["bars_fail_true_pass"] += 1
                agree["nine_clear"] += int(nine < CRACK)
    out["crack_nine_vs_bars"] = agree
    return out


def nine_choice(rows, seeds):
    """How the bars cube's crack call compares with four ways of reading all nine cubes, on the runs of ``seeds``: the
    share of truly cracked parts (true crack density >= 0.05 at the bars cube) read as crack-free (false pass) and of
    crack-free ones read as cracked (false fail). V2's statistic is chosen on seeds 0-3 and checked on 4-7."""
    by = {}
    for r in rows:
        if int(r[0].rsplit("_s", 1)[1]) in seeds:
            by.setdefault((r[0], r[2]), []).append(r)
    stats_ = {"bars cube only": lambda m: m[0], "log-mean of nine": lambda m: math.exp(np.mean(np.log(m + 0.01))) - 0.01,
              "mean of nine": lambda m: float(m.mean()), "median of nine": lambda m: float(np.median(m))}
    out = {}
    T, V = [], {k: [] for k in stats_}
    for v in by.values():
        if len(v) != 9:
            continue
        x = np.array([r[4:] for r in sorted(v, key=lambda r: r[3])])
        T.append(x[0, 3] >= CRACK)
        for k, f in stats_.items():
            V[k].append(f(x[:, 1]) >= CRACK)
    T = np.array(T)
    for k, v in V.items():
        v = np.array(v)
        out[k] = dict(false_pass=float(np.mean(~v[T])), false_fail=float(np.mean(v[~T])), n_cracked=int(T.sum()),
                      n_sound=int((~T).sum()))
    return out


def scatter(names):
    """Build-to-build: designs tested in two or more builds. How often do two builds of one design differ in truth
    (true pass or fail) and in the lab's reading (measured pass or fail)?"""
    tp = mp = n = 0
    for name in names:
        for D in designs(name).values():
            tb = tested(D)
            if len(tb) < 2:
                continue
            tr = [(x["true"] or {}).get("u", 0.0) > 0 for x in tb]
            ob = [(x["obs"] or 0.0) > 0 for x in tb]
            n += 1
            tp += int(len(set(tr)) > 1)
            mp += int(len(set(ob)) > 1)
    return dict(designs=n, true_differs=tp, measured_differs=mp)


def classify(name, D, day):
    tb = tested(D, day)
    if not tb:
        return dict(cls="no tested build")
    truth = []
    for x in tb:
        t = x["true"] or {}
        fd = float(t.get("rel_density", 1.0)) < DENSE
        fc = not bool(t.get("crack_free", True))
        truth.append("both" if fd and fc else "density" if fd else "cracks" if fc else "neither")
    what = sorted(set(truth))
    what = what[0] if len(what) == 1 else "mixed"
    passed = [x for x in tb if (x["obs"] or 0.0) > 0]
    out = dict(n_tests=len(tb), truth=what, measured_pass=len(passed), cls=None)
    if passed:
        wrong = set()
        nine = []
        for x in passed:
            B, t = x["B"], x["true"] or {}
            if not bool(t.get("crack_free", True)) and float(B["meas_crack"]) < CRACK:
                wrong.add("cracks read under 0.05")
            if float(t.get("rel_density", 1.0)) < DENSE and float(B["meas_density"]) >= DENSE:
                wrong.add("density read at or over 0.995")
            am = [m for m in (B.get("all_meas") or []) if None not in m]
            if am:
                nine.append(float(np.mean([m[1] for m in am])) >= CRACK)     # V2's statistic (nine_choice)
        out["cls"] = "measured pass"
        out["misread"] = sorted(wrong) or ["strength or ductility"]
        out["nine_cubes_flag_cracks"] = bool(nine) and any(nine)
    else:
        out["cls"] = "measured fail"
    return out


def main():
    names = sorted(p.name for p in RUNS.iterdir() if p.is_dir())
    meas = measurement(cube_stats(names))
    sc = scatter(names)
    fails = []
    allrec = []
    for name in names:
        lab, rest = name.split("_", 1)
        pol, s = rest.rsplit("_s", 1)
        R = json.loads((RUNS / name / f"{name}.rec.json").read_text())
        Ds = designs(name)
        for r in R["rec"]:
            a = r.get(KEY) or {}
            day = int(round(a.get("day", -1)))
            x = a.get("rec")
            if not isinstance(x, dict):
                continue
            rec = dict(run=name, lab=lab, pol=pol, seed=int(s), day=day, design=int(x["design"]),
                       p_feas=x.get("p_feas"), mean=x.get("mean"), n=x.get("n"), true=x.get("true"))
            allrec.append(rec)
            if (x.get("true") or 0.0) == 0.0:
                rec.update(classify(name, Ds[int(x["design"])], day))
                fails.append(rec)
    # the first build after each repeat was sent (Sterling's 542): measured pass or fail against the truth
    rep = dict(n=0, disagree=0, meas_pass_true_fail=0, meas_fail_true_pass=0)
    for name in names:
        if "random_uniform" in name:
            continue
        R = json.loads((RUNS / name / f"{name}.rec.json").read_text())
        for o in (R.get("outcome") or {}).get(KEY, []) or []:
            for b in o["builds"][:1]:
                if not b["tested"] or b["measured_u"] is None or b["true_u"] is None:
                    continue
                rep["n"] += 1
                mp_, tp_ = b["measured_u"] > 0, b["true_u"] > 0
                rep["disagree"] += int(mp_ != tp_)
                rep["meas_pass_true_fail"] += int(mp_ and not tp_)
                rep["meas_fail_true_pass"] += int(tp_ and not mp_)
    cubes = cube_stats(names)
    nine = {"seeds 0-3 (choose)": nine_choice(cubes, (0, 1, 2, 3)), "seeds 4-7 (check)": nine_choice(cubes, (4, 5, 6, 7))}
    out = dict(measurement=meas, scatter=sc, repeats=rep, nine_choice=nine, failed=fails, n_rec=len(allrec))
    (HERE / "causes606.json").write_text(json.dumps(out, indent=1, default=str))
    return out


def summarize(out, final_only=True, excl_uniform=True):
    F = [f for f in out["failed"] if (not final_only or f["day"] == 365)
         and (not excl_uniform or f["pol"] != "random_uniform")]
    from collections import Counter
    c = Counter((f["cls"], f.get("truth")) for f in F)
    m = Counter(tuple(f.get("misread", [])) for f in F if f["cls"] == "measured pass")
    # of the failures whose cracks were misread, those the nine cubes' mean reading would have failed on cracks
    nine = sum(1 for f in F if f["cls"] == "measured pass" and any("crack" in x for x in f.get("misread", []))
               and f.get("nine_cubes_flag_cracks"))
    return len(F), c, m, nine


if __name__ == "__main__":
    o = main()
    print(json.dumps(dict(scatter=o["scatter"], repeats=o["repeats"], nine_choice=o["nine_choice"]), indent=1))
    for fo in (True, False):
        n, c, m, nine = summarize(o, fo)
        print("final only" if fo else "all dates", n, dict(c), dict(m), "nine cubes flag cracks:", nine)
