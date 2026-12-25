"""Why designs fail: every design of a traced run, the step that ended it, its settings, and whether its settings or its
composition caused it (issue 591, round 7, step 1).

    cd vertical-lab
    python out/twin6/checks/acqopt591/round7/failures.py TRACE.trace.json.xz [...] --out DIR

Reads ``trace_row.py``'s traces. A design is *started* once a lot of it exists or an action on it is pending; it has a
*result* once the planner has a tensile test of it (aluminum); it is *in flight* while the engine or the planner has
work queued on it; otherwise it has *failed*, and the step that ended it is the last one it reached:

* ``atomize``: every atomizer run of its lot failed (no powder);
* ``powder``: some runs worked but the lot gave less than the 30 g a print takes;
* ``print: density``: the bars' part (the design's own print settings) read below the 0.98 density gate, so it was
  never tested; ``print: cracks``: crack density at or above 0.3; ``print: both``;
* ``other``: none of these (for example powder enough and no print queued).

A result scored 0 by the planner is split the same way: ``density bar`` (its part read below 0.995), ``cracks``
(0.05 or more), ``burden`` (MBS above 0.174), or above 0.

**Settings or composition.** For each failure the twin's own truth is asked what the same composition would have done
at the planners' default settings (``policies.AL_PROC``: 150 K superheat, 200 mbar, amplitude 0.8; 300 W, 1,000 mm/s,
110 um hatch, 30 um layers, 150 degC plate):

* ``atomize``: the physics' failure chance of a run (``physics.atomize``) at the picked settings and at the defaults,
  each at the true superheat the believed liquidus gives. *Settings* if the picked chance is at least 0.15 higher and
  the default's below 0.3; *composition* if the default's is 0.3 or more (a liquidus believed too low: a cold melt
  whatever the setting); else *chance* (the 6 % floor and round 4's learning curve);
* ``powder``: the expected in-cut yield (usable fraction times the 20-63 um cut) at both;
* ``print``: the true part (``AlTruth.build``, deterministic) at the picked and the default print settings, from the
  lot's powder (the design's composition, the lot's true oxygen and satellites). *Settings* if the default part is
  sound (porosity below 0.02 and cracks below 0.3) and the picked one is not; *composition* if neither is (cracking
  from the solidification range, or porosity from the powder); *scatter* if the true picked part is sound and only its
  reading (round 6b's part scatter, doubled at the window's limits by round 6c's ``hetero``) missed the gate.

Writes ``DIR/failures.json`` (per run: counts by step and cause, the share of settings at a bound per step) and
``DIR/failures.md``. Everything is simulated.
"""
from __future__ import annotations

import json
import lzma
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, ".")
from twin import physics as ph            # noqa: E402
from twin import policies as P1           # noqa: E402
from twin import spaces as SP             # noqa: E402
from twin.truth_al import AlTruth         # noqa: E402

PROC0 = dict(P1.AL_PROC)
ATOM = [v.name for v in SP.ATOMIZER]
LPBF = [v.name for v in SP.LPBF]
VARS = {v.name: v for v in SP.ATOMIZER + SP.LPBF}


def unit(name, x):
    v = VARS[name]
    if v.log:
        return (math.log(x) - math.log(v.lo)) / (math.log(v.hi) - math.log(v.lo))
    return (x - v.lo) / (v.hi - v.lo)


def at_bound(d: dict, names, tol=0.05) -> list:
    return [n for n in names if d.get(n) is not None and (unit(n, d[n]) <= tol or unit(n, d[n]) >= 1 - tol)]


def edge(d: dict, names) -> float:
    return max((min(abs(2 * unit(n, d[n]) - 1), 1.0) for n in names if d.get(n) is not None), default=0.0)


def p_fail(sh_true, pour):
    return 0.06 + 0.55 / (1 + math.exp((sh_true - 70.0) / 14.0)) + 0.15 / (1 + math.exp(-(pour - 340) / 25))


def yield_exp(sh_true, pour, amp):
    coarsen = 1.55 * (1 + 0.55 * (pour - 200.0) / 200.0) * (1.25 - 0.45 * (amp - 0.3) / 0.7)
    d50 = ph.lang_d50_um("Al") * coarsen
    usable = 0.91 * (1 - 0.25 / (1 + math.exp((sh_true - 90) / 15)))
    return usable * ph.lognorm_frac(d50, 1.6, 20.0, 63.0)


def comp_of(design):
    c = {e: float(design.get(e, 0.0)) for e in SP.AL.elements if design.get(e, 0.0) > 0}
    c["Al"] = 100.0 - sum(c.values())
    return c


def classify_al(rec, truth):
    """(status, step, cause, detail) for one aluminum design."""
    des = rec["design"]
    lots, builds = rec["lots"], rec["builds"]
    if not lots and not rec["pending"] and not rec["todo"]:
        return None
    if rec["tests"]:
        if rec["obs"]:
            u = max(rec["obs"])
        else:
            u = None
        b = [x for x in builds if x.get("tested")]
        b = b[0] if b else (builds[0] if builds else {})
        if u is not None and u > 0:
            return ("result", "above 0", None, {})
        why = "density bar" if (b.get("meas_density") or 1) < 0.995 else \
            "cracks" if (b.get("meas_crack") or 0) >= 0.05 else "burden or strength"
        return ("result", why, None, dict(meas_density=b.get("meas_density"), true_porosity=b.get("true_porosity")))
    if rec["pending"] or rec["todo"]:
        return ("in flight", None, None, {})
    TLb, TLt = rec.get("TL_believed"), rec.get("TL_true")
    if not lots:
        return ("failed", "other", None, dict(why="no lot"))
    L = lots[0]
    proc = L.get("proc") or {k: des.get(k) for k in ATOM}
    good = [r for r in L["runs"] if not r["failed"]]
    sh_pick = (TLb + proc["superheat_K"] - TLt) if (TLb is not None and TLt is not None) else None
    sh_def = (TLb + PROC0["superheat_K"] - TLt) if (TLb is not None and TLt is not None) else None
    det = dict(atom=proc, atom_bound=at_bound(proc, ATOM), print=None)
    if not good:
        pf = p_fail(sh_pick, proc["pour_mbar"]) if sh_pick is not None else None
        p0 = p_fail(sh_def, PROC0["pour_mbar"]) if sh_def is not None else None
        det.update(p_fail_pick=pf, p_fail_default=p0, sh_true=sh_pick, causes=[r.get("cause") for r in L["runs"]])
        if pf is None:
            cause = "unknown"
        elif p0 >= 0.3:
            cause = "composition"
        elif pf - p0 >= 0.15:
            cause = "settings"
        else:
            cause = "chance"
        return ("failed", "atomize", cause, det)
    if not builds:
        if (L.get("cut_g") or 0) < 30:
            y_pick = yield_exp(sh_pick, proc["pour_mbar"], proc["amplitude"]) if sh_pick is not None else None
            y_def = yield_exp(sh_def, PROC0["pour_mbar"], PROC0["amplitude"]) if sh_def is not None else None
            det.update(cut_g=L.get("cut_g"), yield_pick=y_pick, yield_default=y_def, good_runs=len(good))
            cause = "settings" if (y_pick is not None and y_def is not None and y_def > 1.5 * y_pick) else \
                "chance"
            return ("failed", "powder", cause, det)
        return ("failed", "other", None, dict(det, why="powder enough, no build", cut_g=L.get("cut_g")))
    B = builds[0]
    md, mc = B.get("meas_density"), B.get("meas_crack")
    lowd, crk = (md is not None and md < 0.98), (mc is not None and mc >= 0.3)
    step = "print: both" if (lowd and crk) else "print: density" if lowd else "print: cracks" if crk else "other"
    if step == "other":
        return ("failed", "other", None, dict(det, why="sound build, no test"))
    pp = dict(B.get("params") or {})
    pr = {k: pp.get(k, des.get(k)) for k in LPBF}
    lot = dict(composition=comp_of(des), oxygen_ppm=L.get("oxygen_true") or 1000.0,
               satellite_frac=L.get("sat_true") or 0.1)
    part_pick = truth.build(lot, dict(pr), None)
    part_def = truth.build(lot, {k: PROC0[k] for k in LPBF}, None)
    sound = lambda p: p["porosity"] < 0.02 and p["crack_density"] < 0.3          # noqa: E731
    det.update(print=pr, print_bound=at_bound(pr, LPBF), edge=edge(pr, LPBF), meas_density=md, meas_crack=mc,
               true_porosity=B.get("true_porosity"), true_crack=B.get("true_crack"), pores=B.get("pores"),
               edge_mult=B.get("edge_mult"), nz_por=B.get("nz_por"),
               cf_porosity_pick=part_pick["porosity"], cf_porosity_default=part_def["porosity"],
               cf_crack_pick=part_pick["crack_density"], cf_crack_default=part_def["crack_density"],
               cf_pores_pick=part_pick["pores"], lof=part_pick["melt_pool"]["lof"], kh=part_pick["melt_pool"]["kh"])
    tp, tc = B.get("true_porosity"), B.get("true_crack")
    if tp is not None and tp < 0.02 and (tc is None or tc < 0.3):
        cause = "scatter"
    elif sound(part_def) and not sound(part_pick):
        cause = "settings"
    elif not sound(part_def):
        cause = "composition"
    else:
        cause = "other"
    return ("failed", step, cause, det)


def summarize(path):
    tr = json.load(lzma.open(path, "rt"))
    seed = tr["cfg"]["seed"]
    truth = AlTruth(seed)
    c = tr["campaigns"]["flaime_al"]
    rows = []
    for rec in c["designs"]:
        r = classify_al(rec, truth)
        if r is None:
            continue
        rows.append((rec, r))
    st = Counter(r[0] for _, r in rows)
    steps = Counter(r[1] for _, r in rows if r[0] == "failed")
    causes = Counter((r[1], r[2]) for _, r in rows if r[0] == "failed")
    res = Counter(r[1] for _, r in rows if r[0] == "result")
    # settings at a bound, per step: share of the 3 atomizer and 5 print settings of the designs (as picked)
    bound = defaultdict(list)
    for rec, r in rows:
        d = rec["design"]
        key = r[1] if r[0] == "failed" else ("result" if r[0] == "result" else "in flight")
        bound[key].append(len(at_bound(d, ATOM + LPBF)) / 8.0)
    cpu = tr.get("cpu_s")
    out = dict(path=str(path), run_id=tr["run_id"], policy=tr["cfg"]["policy"], lab=tr["cfg"]["lab"], seed=seed,
               cpu_s=cpu, n_started=sum(st.values()), status=dict(st), failed_by_step=dict(steps),
               failed_by_step_cause={f"{a} | {b}": n for (a, b), n in sorted(causes.items(), key=lambda kv: -kv[1])},
               results_by_reason=dict(res), bound_share_by_step={k: round(float(np.mean(v)), 3) for k, v in bound.items()},
               n_bound_by_step={k: len(v) for k, v in bound.items()})
    # medians of the settings by step
    med = {}
    for key in set(r[1] for _, r in rows if r[0] == "failed") | {"result"}:
        ds = [rec["design"] for rec, r in rows if (r[1] == key and r[0] == "failed") or (key == "result" and r[0] == "result")]
        if ds:
            med[key] = {n: round(float(np.median([d[n] for d in ds])), 2) for n in ATOM + LPBF}
    out["median_settings_by_step"] = med
    # print failures: where the porosity came from (true pore types at the picked settings)
    pt = Counter()
    for rec, r in rows:
        if r[0] == "failed" and r[1].startswith("print") and r[3].get("cf_pores_pick"):
            p = r[3]["cf_pores_pick"]
            pt[max(p, key=lambda k: p[k])] += 1
    out["print_failure_main_pore"] = dict(pt)
    out["designs"] = [dict(id=rec["id"], status=r[0], step=r[1], cause=r[2],
                           **{k: v for k, v in r[3].items() if k in ("p_fail_pick", "p_fail_default", "sh_true",
                                                                       "cut_g", "yield_pick", "yield_default",
                                                                       "meas_density", "meas_crack", "true_porosity",
                                                                       "true_crack", "edge_mult", "nz_por",
                                                                       "cf_porosity_pick", "cf_porosity_default",
                                                                       "cf_crack_pick", "cf_crack_default", "lof", "kh",
                                                                       "atom_bound", "print_bound")},
                           settings={n: rec["design"].get(n) for n in ATOM + LPBF},
                           k=sum(1 for e in SP.AL.elements if rec["design"].get(e, 0) > 0))
                      for rec, r in rows]
    return out


def main(argv):
    paths = [a for a in argv if not a.startswith("--")]
    outdir = Path(argv[argv.index("--out") + 1]) if "--out" in argv else Path(".")
    paths = [p for p in paths if p != str(outdir)]
    outdir.mkdir(parents=True, exist_ok=True)
    res = [summarize(p) for p in paths]
    (outdir / "failures.json").write_text(json.dumps(res, indent=1, default=float))
    lines = []
    for r in res:
        lines.append(f"### {r['policy']} ({r['lab']}, seed {r['seed']})\n")
        lines.append(f"Started {r['n_started']}: " + ", ".join(f"{k} {v}" for k, v in r["status"].items()) + "\n")
        lines.append("| Step that ended it | Cause | Designs |\n|---|---|---|")
        for k, n in r["failed_by_step_cause"].items():
            a, b = k.split(" | ")
            lines.append(f"| {a} | {b} | {n} |")
        lines.append("")
        lines.append("Results: " + ", ".join(f"{k} {v}" for k, v in r["results_by_reason"].items()) + "\n")
        lines.append("Share of the 8 settings within 5 % of a bound, by outcome: " +
                     ", ".join(f"{k} {v:.2f} (n={r['n_bound_by_step'][k]})" for k, v in r["bound_share_by_step"].items()) + "\n")
    (outdir / "failures.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1:])
