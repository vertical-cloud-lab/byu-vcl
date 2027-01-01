"""PR 606 stage 0, decision 10 (2026-12-31; requested by Claude Code in the PR thread, not decided by Sterling, who
can still change it): what the start data can support, seed by seed.

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/proxy/startfit_s0.py      # -> startfit_s0.json, startfit_s0.md

The fitted proxy (``twin/opt/proxy_s0.py``) learns from the lab's strength readings of the eight start designs, the
old start every model-based arm makes first. The pilot's ``gpbo7`` runs made exactly those eight (``test_proxy_s0``),
so their traces show, for each lab and seed, when each start design's strength came back and what the lab read:

* **Aluminum**: every tensile test's measured yield strength (``tests[].ys``, the lab's reading). From these the
  proxy is fitted as the planner fits it (``proxy_s0.fit``: one row a design, the mean of its readings), with the
  readings back by day 120, 240 and 365, and at the first day at least ``N_FIT`` designs have one.
* **Copper**: the traces keep only whether a large deposit had its tensile test, not the reading, so the counts are
  shown and no fit; copper's fits are in the smoke runs' logs (``proxy_s0`` lines) and will be in stage 0's.

A funnel run's schedule differs from ``gpbo7``'s (the funnel makes other designs in between), so the days are an
estimate of when its fit exists; the readings of a design are the lab's for that design either way.

**Scoring, which alone reads the truth** (fixed before any score was seen, and nothing was tuned afterward):

1. ``rho_coef``: Spearman correlation with the old proxy (the truth's own coefficients) over the 256 random designs of
   ``stage0/review/proxy_corr_s0.py`` (``spaces.SPACES[key].sample(256, seed=1000 + seed)``, beta 0), the number that
   was 0.96 for the version before decision 10. Both include the funnel's mineral-burden penalty, which they share;
   ``rho_coef_strength`` compares the strength parts alone.
2. ``rho_u``: Spearman correlation with the true utility over the designs of ``stage0/arms/wrong_s0_arrays.npz`` with a
   positive true utility (5,000 uniform designs a seed in the planners' limits, seeds 0-7).
3. ``top24_u``: the mean true utility of the 24 designs the proxy ranks first among those the pilot's screen passes in
   that sample (what the funnel's shortlist does), beside random picks among them (``random_u``) and the old and
   pre-decision-10 proxies' picks.

The same scores are given for the version before decision 10 (``knowstruth``) and the old proxy (``truthproxy``).
Everything is simulated.
"""
from __future__ import annotations

import json
import lzma
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[5]
sys.path.insert(0, str(LAB))
from twin import policies as P1  # noqa: E402
from twin import spaces, usgs  # noqa: E402
from twin.opt import proxy_s0  # noqa: E402

RUNS = LAB / "out" / "twin6" / "checks" / "pilot606" / "results" / "runs"
ARR = LAB / "out" / "twin6" / "checks" / "pilot606" / "stage0" / "arms" / "wrong_s0_arrays.npz"
KEYS = ("flaime_al", "onr_cu")
LABS = ("conventional", "vertical")
DAYS = (120, 240, 365)
ONES = {k: 1.0 for k in P1.PROXY_KEYS}


def readings(lab, seed, key):
    """Each start design's readings: [(day, ys)] (aluminum) or [(day, None)] (copper: a tensile test, no reading)."""
    T = json.load(lzma.open(RUNS / f"{lab}_gpbo7_s{seed}" / f"{lab}_gpbo7_s{seed}.trace_tested.json.xz"))
    sp = spaces.SPACES[key]
    fp = proxy_s0.Proxy(key, seed)
    first = sorted(T["campaigns"][key]["designs"], key=lambda d: d["id"])[:8]
    out = {i: [] for i in range(8)}
    comp = {}
    for d in first:
        i = fp.match(sp.composition(d["design"]))
        comp[i] = sp.composition(d["design"])
        if key == "flaime_al":
            out[i] += [(float(t["t_d"]), float(t["ys"])) for t in d["tests"] if t.get("ys") is not None]
        else:
            out[i] += [(float(b["t_d"]), None) for b in d["builds"]
                       if b.get("mode") == "blown_large" and b.get("tensile")]
    return out, comp


def fit_by(key, R, comp, day):
    rows = [(comp[i], float(np.mean([y for t, y in r if t <= day]))) for i, r in sorted(R.items())
            if any(t <= day for t, _ in r)]
    return proxy_s0.fit(key, rows), len(rows)


def first_fit_day(R):
    t = sorted(min(t for t, _ in r) for r in R.values() if r)
    return t[proxy_s0.N_FIT - 1] if len(t) >= proxy_s0.N_FIT else None


def scorer(key, seed, Z):
    """The scores of one proxy function f(comp, out) for one seed."""
    al = key == "flaime_al"
    sp = spaces.SPACES[key]
    comps256 = [sp.composition({e: d.get(e, 0.0) for e in sp.elements}) for d in sp.sample(256, seed=1000 + seed)]
    o = {"beta_900": 0.0}
    old256 = np.array([P1.mis_proxy(al, ONES, c, o) for c in comps256])
    pen256 = np.array([proxy_s0.penalty(al, c, o) for c in comps256])
    W, u = Z[f"s{seed}_{key}_W"], Z[f"s{seed}_{key}_u"]
    els = list(sp.elements)
    compsW = [{**{e: float(w) for e, w in zip(els, row)}} for row in W]
    for c in compsW:
        c["Al" if al else "Cu"] = 100.0 - sum(c.values())
    beta = Z[f"s{seed}_{key}_pilot_beta_900"] if not al else np.zeros(len(u))
    if al:
        passes = (1.3 * Z[f"s{seed}_{key}_pilot_kou_K"] < 250) & (Z[f"s{seed}_{key}_pilot_liquidus_C"] < 900)
    else:
        passes = ((Z[f"s{seed}_{key}_pilot_liquidus_C"] <= 1250) & (Z[f"s{seed}_{key}_pilot_freezing_range_K"] < 110)
                  & (beta < 0.3))
    passes &= Z[f"s{seed}_{key}_mineral"].astype(bool)
    pos = u > 0
    ok = np.flatnonzero(passes)

    def score(f):
        v256 = np.array([f(c, o) for c in comps256])
        vW = np.array([f(c, {"beta_900": float(b)}) for c, b in zip(compsW, beta)])
        top = ok[np.argsort(-vW[ok], kind="stable")[:24]]
        same = np.ptp(v256) == 0
        return dict(rho_coef=None if same else round(float(spearmanr(v256, old256).statistic), 3),
                    rho_coef_strength=None if same else round(float(spearmanr(v256 + pen256, old256 + pen256)
                                                                        .statistic), 3),
                    rho_u=None if np.ptp(vW[pos]) == 0 else round(float(spearmanr(vW[pos], u[pos]).statistic), 3),
                    top24_u=round(float(u[top].mean()), 4))
    return score, dict(random_u=round(float(u[ok].mean()), 4), n_pass=int(len(ok)),
                       best_u=round(float(u.max()), 4))


def main():
    Z = np.load(ARR)
    out, md = {}, []
    for key in KEYS:
        al = key == "flaime_al"
        for lab in LABS:
            for seed in range(8):
                R, comp = readings(lab, seed, key)
                rec = dict(lab=lab, seed=seed, key=key,
                           read_by={d: sum(1 for r in R.values() if any(t <= d for t, _ in r)) for d in DAYS},
                           first_fit_day=first_fit_day(R),
                           readings={int(i): [[round(t, 2), y] for t, y in r] for i, r in R.items()})
                if al:
                    score, base = scorer(key, seed, Z)
                    rec["base"] = base
                    rec["knowstruth"] = score(lambda c, o, f=P1.proxy_factors(seed): P1.mis_proxy(True, f, c, o))
                    rec["truthproxy"] = score(lambda c, o: P1.mis_proxy(True, ONES, c, o))
                    fits = {}
                    days = ([("first", rec["first_fit_day"])] if rec["first_fit_day"] else []) + \
                        [(str(d), d) for d in DAYS]
                    for name, d in days:
                        m, n = fit_by(key, R, comp, d)
                        fits[name] = dict(day=d, n=n, fitted=m is not None)
                        if m is not None:
                            fits[name].update(m.summary())
                            fits[name].update(score(lambda c, o, m=m: m.value(c, o)))
                    rec["fits"] = fits
                out[f"{key}/{lab}/s{seed}"] = rec
    (HERE / "startfit_s0.json").write_text(json.dumps(out, indent=1))
    # ------------------------------------------------------------------ the report
    md.append("# Decision 10: what the start data support, seed by seed (simulated)\n")
    md.append("Written by `startfit_s0.py` from the pilot's `gpbo7` traces (the same eight start designs). "
              "The truth is read only to score. Nothing was tuned after these scores were seen.\n")
    for key in KEYS:
        md.append(f"\n## {key}\n")
        if key == "flaime_al":
            md.append("| Lab | Seed | Start designs read by day 120 / 240 / 365 | First fit (day) | Fit at 365: "
                      "designs, alpha | rho with the truth's coefficients (as ranked / strength only) | rho with "
                      "true utility | Top-24 true utility (random pick) | Before decision 10: rho coef / rho u / "
                      "top-24 | Old proxy: rho u / top-24 |")
            md.append("|---|---|---|---|---|---|---|---|---|---|")
        else:
            md.append("| Lab | Seed | Start designs with a tensile test by day 120 / 240 / 365 | First day three "
                      "have one |")
            md.append("|---|---|---|---|")
        for lab in LABS:
            for seed in range(8):
                r = out[f"{key}/{lab}/s{seed}"]
                rb = " / ".join(str(r["read_by"][d]) for d in DAYS)
                ff = "never" if r["first_fit_day"] is None else f"{r['first_fit_day']:.0f}"
                if key != "flaime_al":
                    md.append(f"| {lab} | {seed} | {rb} | {ff} |")
                    continue
                f = r["fits"]["365"]
                if f["fitted"]:
                    fit = f"{f['n']}, {f['alpha']:g}"
                    rc = f"{f['rho_coef']} / {f['rho_coef_strength']}"
                    ru, tu = f["rho_u"], f"{f['top24_u']} ({r['base']['random_u']})"
                else:
                    fit, rc, ru, tu = f"{f['n']}: no fit", "none", "none", f"random order ({r['base']['random_u']})"
                k, t = r["knowstruth"], r["truthproxy"]
                md.append(f"| {lab} | {seed} | {rb} | {ff} | {fit} | {rc} | {ru} | {tu} | "
                          f"{k['rho_coef']} / {k['rho_u']} / {k['top24_u']} | {t['rho_u']} / {t['top24_u']} |")
    (HERE / "startfit_s0.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
