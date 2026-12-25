"""PR 606, step 2: the two halves of gpbo7's miss on feasibility, separated (companion of ``why606.py``).

    cd vertical-lab
    python out/twin6/checks/pilot606/why/why606_meas.py gap          # what the lab measures against the truth's part
    python out/twin6/checks/pilot606/why/why606_meas.py picks RUN... # gpbo7's predictions at its picks against what the
                                                                     # lab then measured on them

* **gap**: every printed cube of round 8's paired runs (every arm, both labs; the trace's ``all_meas``/``all_true``),
  the reported density (the lower of Archimedes and the section) and the section's crack density against the part's
  true density and crack density. The planner's score uses the reported readings (density bar 0.995, crack-free below
  0.05); the truth's score uses the part's own. How often each passes when the other fails.
* **picks**: every pick of a paired gpbo7 run matched to its design in the trace (composition to 0.001 wt % and
  settings, as ``search/frozen.py`` matches them); the first build's bars cube (reported density and crack density) and
  its test (strength, elongation) against the run's own prediction at the pick (the decision log's posterior mean and
  latent sd; the fitted noise from its ``hyper``, in the units of the rows the last fit saw, from the decision's
  snapshot). z = (measured - mean) / sqrt(latent var + noise var); the predicted chance of passing each bar on one
  build, Phi((bar - mean) / predictive sd), against the share of builds that passed. This is round 8's "next rows"
  check (z sd about 1.45 for porosity) restricted to the planner's own picks, by day.

Writes ``gap606.json`` and ``picks606_RUN.json``; ``why606.py report`` does not read them, ``report`` here prints and
writes ``meas606.md``. Everything is simulated.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json                 # noqa: E402
import lzma                 # noqa: E402
import math                 # noqa: E402
import subprocess           # noqa: E402
import sys                  # noqa: E402
import tempfile             # noqa: E402
from pathlib import Path    # noqa: E402

import numpy as np          # noqa: E402

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[4]
R8 = LAB / "out/twin6/checks/acqopt591/round8"
KEY = "flaime_al"
QN = ("ys", "log_el", "log_por", "log_crack")
LOG_POR_FLOOR, CRACK_OFF, EL_FLOOR = 1e-4, 0.01, 0.05
DENSE, CRACK_FREE = 0.995, 0.05


def _phi(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def gap():
    rows = []
    for f in sorted((R8 / "paired/runs").glob("*.trace.json.xz")):
        tr = json.load(lzma.open(f, "rt"))
        C = tr["campaigns"].get(KEY)
        if not C:
            continue
        name = f.name.split(".")[0]
        for D in C["designs"]:
            for B in D.get("builds") or []:
                bars = int(B.get("bars_at", 0))
                for i, (m, t) in enumerate(zip(B.get("all_meas") or [], B.get("all_true") or [])):
                    rows.append((name, i == bars, bool(B.get("tested")) and i == bars, float(m[0]), float(m[1]),
                                 1.0 - float(t[0]), float(t[1])))
    md = np.array([r[3] for r in rows])
    mc = np.array([r[4] for r in rows])
    td = np.array([r[5] for r in rows])
    tc = np.array([r[6] for r in rows])
    bars = np.array([r[1] for r in rows])
    tested = np.array([r[2] for r in rows])

    def tab(sel):
        m_d, t_d = md[sel] >= DENSE, td[sel] >= DENSE
        m_c, t_c = mc[sel] < CRACK_FREE, tc[sel] < CRACK_FREE
        m_f, t_f = m_d & m_c, t_d & t_c
        o = dict(n=int(sel.sum()))
        for nm, a, b in (("density", m_d, t_d), ("crack", m_c, t_c), ("both", m_f, t_f)):
            o[nm] = dict(measured_pass=float(a.mean()), true_pass=float(b.mean()),
                         true_fail_given_measured_pass=float((~b[a]).mean()) if a.any() else None,
                         measured_fail_given_true_pass=float((~a[b]).mean()) if b.any() else None,
                         n_measured_pass=int(a.sum()), n_true_pass=int(b.sum()))
        near = sel & (td >= 0.990) & (td < 0.995)
        o["true_0990_0995_read_as_passing"] = float((md[near] >= DENSE).mean()) if near.any() else None
        o["density_bias_mean"] = float(np.mean(md[sel] - td[sel]))
        o["density_bias_median"] = float(np.median(md[sel] - td[sel]))
        return o

    out = dict(all_cubes=tab(np.ones(len(rows), bool)), bars_cubes=tab(bars), tested_bars=tab(tested),
               n_runs=len({r[0] for r in rows}))
    (HERE / "gap606.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


def _snapdir(run):
    d = Path(tempfile.gettempdir()) / f"why606_snaps_{run}"
    if not d.exists():
        d.mkdir(parents=True)
        subprocess.run(["tar", "-xJf", str(R8 / "paired/logs/decisions" / run / f"{KEY}.snapshots.tar.xz"), "-C",
                        str(d)], check=True)
    return d


def picks(run):
    sys.path.insert(0, str(LAB))
    from twin import spaces as SP
    from twin.opt import acqopt as AO
    dom = AO.Domain(SP.SPACES[KEY])
    E = dom.E
    tr = json.load(lzma.open(R8 / "paired/runs" / f"{run}.trace.json.xz", "rt"))
    C = tr["campaigns"][KEY]
    by = {}
    for D in C["designs"]:
        z = dom.from_design(D["design"])
        by.setdefault(tuple(np.round(z[:E], 3)), []).append((z, D))
    sd_dir = _snapdir(run)
    lp, lc = math.log(1.0 - DENSE), math.log(CRACK_FREE + CRACK_OFF)
    out, n_un = [], 0
    for line in lzma.open(R8 / "paired/logs/decisions" / run / f"{KEY}.decisions.jsonl.xz", "rt"):
        r = json.loads(line)
        snap = np.load(sd_dir / f"d{int(r['idx']):05d}.npz")
        noise = {}
        for q in QN:
            h = (r.get("hyper") or {}).get(q) or {}
            nf = int(h.get("n_fit_rows") or len(snap[f"{q}_Y"]))
            Y = snap[f"{q}_Y"][:max(nf, 2)]
            noise[q] = float(h.get("noise", 0.0)) * float(np.var(Y, ddof=1)) if len(Y) > 1 else 0.0
        for j, p in enumerate(r.get("picks") or []):
            z = np.asarray(p["z"], float)
            cand = [D for zz, D in by.get(tuple(np.round(z[:E], 3)), [])
                    if np.allclose(zz[E:], z[E:], rtol=1e-3, atol=1e-3)]
            rec = dict(day=r["day"], idx=r["idx"], j=j, matched=bool(cand))
            if not cand:
                n_un += 1
                out.append(rec)
                continue
            D = cand[0]
            builds = sorted(D.get("builds") or [], key=lambda B: (B["t_d"], B["id"]))
            lots = D.get("lots") or []
            rec.update(n_lots=len(lots), made=any(float(L.get("cut_g") or 0) >= 30 for L in lots), built=bool(builds))
            mu, sd = dict(zip(QN, p["mu"])), dict(zip(QN, p["sd"]))
            psd = {q: math.sqrt(sd[q] ** 2 + noise[q]) for q in QN}
            rec.update(mu=mu, sd=sd, psd=psd,
                       p_dens_latent=_phi((lp - mu["log_por"]) / max(sd["log_por"], 1e-12)),
                       p_crack_latent=_phi((lc - mu["log_crack"]) / max(sd["log_crack"], 1e-12)),
                       p_dens_pred=_phi((lp - mu["log_por"]) / max(psd["log_por"], 1e-12)),
                       p_crack_pred=_phi((lc - mu["log_crack"]) / max(psd["log_crack"], 1e-12)))
            if builds:
                B = builds[0]
                y = dict(log_por=math.log(max(1.0 - float(B["meas_density"]), LOG_POR_FLOOR)),
                         log_crack=math.log(max(float(B["meas_crack"]), 0.0) + CRACK_OFF))
                tests = sorted(D.get("tests") or [], key=lambda t: t["t_d"])
                if B.get("tested") and tests:
                    y.update(ys=float(tests[0]["ys"]), log_el=math.log(max(float(tests[0]["el"]), EL_FLOOR)))
                rec.update(y=y, z={q: (y[q] - mu[q]) / max(psd[q], 1e-12) for q in y},
                           dens_pass=float(B["meas_density"]) >= DENSE, crack_pass=float(B["meas_crack"]) < CRACK_FREE,
                           true_dens_pass=float(B["true_porosity"]) <= 1 - DENSE,
                           true_crack_pass=float(B["true_crack"]) < CRACK_FREE, days_to_build=B["t_d"] - r["day"])
            out.append(rec)
    (HERE / f"picks606_{run}.json").write_text(json.dumps(dict(run=run, unmatched=n_un, picks=out), default=float))
    print(run, len(out), "picks,", n_un, "unmatched,", sum(1 for x in out if x.get("y")), "built", flush=True)


def report():
    L = ["# What the lab measures, and how gpbo7's predictions at its picks compare (PR 606, step 2)", "",
         "`why606_meas.py`. Everything is simulated.", ""]
    g = json.loads((HERE / "gap606.json").read_text())
    L += ["## 1. The reported readings against the part's own (every printed cube, round 8's paired runs)", "",
          "| Cubes | n | Bar | Reported pass | True pass | True fail when reported pass | Reported fail when true pass |",
          "|---|---|---|---|---|---|---|"]
    for nm in ("all_cubes", "bars_cubes", "tested_bars"):
        t = g[nm]
        for b in ("density", "crack", "both"):
            x = t[b]
            L.append(f"| {nm.replace('_', ' ')} | {t['n']} | {b} | {x['measured_pass']:.3f} | {x['true_pass']:.3f} | "
                     f"{x['true_fail_given_measured_pass']:.3f} | {x['measured_fail_given_true_pass']:.3f} |")
    L += ["", f"Reported minus true density: mean {g['all_cubes']['density_bias_mean']:+.4f}, median "
          f"{g['all_cubes']['density_bias_median']:+.4f}; a true density of 0.990-0.995 reads as passing in "
          f"{g['all_cubes']['true_0990_0995_read_as_passing']:.0%} of cubes.", ""]
    P = []
    for f in sorted(HERE.glob("picks606_*.json")):
        d = json.loads(f.read_text())
        P += [dict(x, run=d["run"]) for x in d["picks"]]
    if P:
        L += ["## 2. gpbo7's prediction at each pick against the first build and test of it", "",
              "| Days | Picks | Built | z sd: ys | log el | log por | log crack | 95 % coverage: log por | log crack | "
              "P(density bar), predicted / built passing | P(crack-free), predicted / passing | P(both) / both | "
              "Both pass in the truth |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for lo, hi in ((0, 180), (180, 240), (240, 300), (300, 366), (0, 366)):
            ps = [x for x in P if lo <= x["day"] < hi and x.get("y")]
            if not ps:
                continue
            zsd = {}
            cov = {}
            for q in QN:
                zs = np.array([x["z"][q] for x in ps if q in x["z"]])
                zsd[q] = float(np.std(zs)) if len(zs) else float("nan")
                cov[q] = float(np.mean(np.abs(zs) <= 1.96)) if len(zs) else float("nan")
            pdp = np.mean([x["p_dens_pred"] for x in ps])
            pcp = np.mean([x["p_crack_pred"] for x in ps])
            pbp = np.mean([x["p_dens_pred"] * x["p_crack_pred"] for x in ps])
            dp = np.mean([x["dens_pass"] for x in ps])
            cp = np.mean([x["crack_pass"] for x in ps])
            bp = np.mean([x["dens_pass"] and x["crack_pass"] for x in ps])
            tb = np.mean([x["true_dens_pass"] and x["true_crack_pass"] for x in ps])
            n_all = sum(1 for x in P if lo <= x["day"] < hi)
            L.append(f"| {lo}-{min(hi, 365)} | {n_all} | {len(ps)} | " + " | ".join(f"{zsd[q]:.2f}" for q in QN)
                     + f" | {cov['log_por']:.2f} | {cov['log_crack']:.2f} | {pdp:.2f} / {dp:.2f} | {pcp:.2f} / {cp:.2f} | "
                     f"{pbp:.2f} / {bp:.2f} | {tb:.2f} |")
        L += ["", "Mean z at the picks (measured - predicted, in predictive sd): "
              + ", ".join(f"{q} {np.mean([x['z'][q] for x in P if x.get('y') and q in x['z']]):+.2f}" for q in QN), ""]
        built = [x for x in P if x.get("y")]
        L += ["**P(both bars) predicted on one build against the share of built picks passing both** (binned):", "",
              "| Predicted | Picks | Mean predicted | Passing (reported) | Passing (true part) |", "|---|---|---|---|---|"]
        for lo, hi in ((0, .1), (.1, .3), (.3, .5), (.5, .7), (.7, .9), (.9, 1.01)):
            s = [x for x in built if lo <= x["p_dens_pred"] * x["p_crack_pred"] < hi]
            if s:
                L.append(f"| {lo:.1f}-{min(hi, 1):.1f} | {len(s)} | {np.mean([x['p_dens_pred'] * x['p_crack_pred'] for x in s]):.2f} | "
                         f"{np.mean([x['dens_pass'] and x['crack_pass'] for x in s]):.2f} | "
                         f"{np.mean([x['true_dens_pass'] and x['true_crack_pass'] for x in s]):.2f} |")
    (HERE / "meas606.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "gap":
        gap()
    elif a[0] == "picks":
        for run in a[1:]:
            picks(run)
    elif a[0] == "report":
        report()


# ---------------------------------------------------------------------------------------------------- phantom
def phantom(runs):
    """qLogNEI's baseline holds every tested design, the old start's too, and ``bo7.Acq``'s objective has no
    mineral-burden cap (the search keeps candidates under it as a linear limit, ``_BO7.MBS_CAP``): a tested design above
    the cap that met both bars counts at its uncapped utility, though the planner's own score (``al_obs_utility``) and
    the truth give it 0. Per decision (its snapshot): the best such 'phantom' (the uncapped utility from its measured
    strength, elongation and burden, which the fitted models reproduce at a tested row) against the best observed
    utility. Writes ``phantom606.json``."""
    sys.path.insert(0, str(LAB))
    from twin import policies as P1
    from twin import usgs
    from twin.opt import bo7
    from twin.opt import acqopt as AO
    from twin import spaces as SP
    dom = AO.Domain(SP.SPACES[KEY])
    row = bo7.mbs_row(dom)
    ref = P1._ref_cmdri()
    out = {}
    for run in runs:
        sd_dir = _snapdir(run)
        recs = []
        for line in lzma.open(R8 / "paired/logs/decisions" / run / f"{KEY}.decisions.jsonl.xz", "rt"):
            r = json.loads(line)
            s = np.load(sd_dir / f"d{int(r['idx']):05d}.npz")
            base, obs = s["base"], s["obs"]
            Xq, Yp, Yc = s["log_por_X"], s["log_por_Y"], s["log_crack_Y"]
            best_ph, n_ph = 0.0, 0
            for i, x in enumerate(base):
                w = dom.from_unit(x[None])[0][:dom.E]
                mbs = float(row @ w)
                if mbs <= bo7.AL_MBS_MAX:
                    continue
                hit = [k for k in range(len(Xq)) if np.array_equal(Xq[k], x)]
                if not hit:
                    continue
                k = hit[0]
                dens = 1.0 - math.exp(Yp[k]) if Yp[k] > math.log(LOG_POR_FLOOR) + 1e-9 else 1.0
                crack = math.exp(Yc[k]) - CRACK_OFF
                if not (dens >= DENSE and crack < CRACK_FREE):
                    continue
                ys, el = float(s["ys_Y"][i]), math.exp(float(s["log_el_Y"][i]))
                comp = SP.SPACES[KEY].composition({e: float(w[j]) for j, e in enumerate(dom.elements)})
                b = usgs.mineral_burden(comp)
                u = (P1.d_(ys, 150, 400) * P1.d_(el, 2, 15) * P1.d_(1.5 * ref - b["cmdri_log"], 0, 1.5 * ref)) ** (1 / 3)
                n_ph += 1
                best_ph = max(best_ph, float(u))
            bo = float(obs.max()) if len(obs) else 0.0
            recs.append(dict(day=r["day"], best_obs=bo, phantom=best_ph, n_phantom=n_ph, above=best_ph > bo + 1e-9))
        out[run] = recs
        ab = [x for x in recs if x["above"]]
        print(run, len(recs), "decisions;", len(ab), "with a phantom above the best observed",
              f"(days {min((x['day'] for x in ab), default=0):.0f}-{max((x['day'] for x in ab), default=0):.0f})",
              flush=True)
    (HERE / "phantom606.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__" and sys.argv[1:2] == ["phantom"]:
    phantom(sys.argv[2:])
