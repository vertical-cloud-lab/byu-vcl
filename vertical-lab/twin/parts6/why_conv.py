"""Why the conventional lab's horn (P6) campaigns find a print window late, and fail design values more often when the
screen checks less. A trace of the conventional arm, which is deterministic and cheap, under both sets of checks.

    python -m twin.parts6.why_conv [out.md]        # out/parts6/why_conventional_p6.md

It runs the conventional lab's 24 seeds of P6 twice on the current engine: with thread 3's checks (tensile, density,
defects: the rerun) and with the checks reported at 4cd5c94 (also fatigue and thermal conductivity, restored by
setting the part's ``needs`` back). Every judgment of a bars set, the coupon that opened the print window (D1) and
every design-value check (G3) are recorded against the truth. The other parts' starting compositions are checked for
cracking too. Every number is simulated.
"""
from __future__ import annotations

import collections
import sys
from pathlib import Path

import numpy as np

from twin.parts6 import engine as E
from twin.parts6 import network as N
from twin.parts6 import policies as P
from twin.parts6 import sources as S

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "out" / "parts6"
H = 24.0
VARIANTS = (("as reported at 4cd5c94 (tensile, fatigue, conductivity)", ("tensile", "fatigue", "thermal")),
            ("thread 3's (tensile only; this rerun)", ("tensile",)))


def trace(pid, seed, days=1826):
    """One conventional campaign with its judgments, its D1 coupon and its design-value checks."""
    r = E.Run(pid, "conventional", seed, days)
    pol = P.ARMS["conventional"](r, seed)
    tr, part = r.truth, r.part
    lo = np.array([b[0] for b in part.x_bounds])
    hi = np.array([b[1] for b in part.x_bounds])
    ev = dict(seed=seed, judge=[], cuts=[], d1=None, dv=[])
    decide0 = pol.decide

    def decide(run, t, free):
        st0, u0 = pol.state, pol.u.copy()
        out = decide0(run, t, free)
        worst = "(not at a judgment)"
        if st0 == "judge" and pol.state != "judge":
            done = [b for b in run.bars[pol.n_bars0:] if b.get("full")]
            if done:
                m = done[-1]["meas"]
                mg = {"density": (m["dens"] - part.density_min) * 0.5, "defects": (0.12 - m["defects"]) / 0.12}
                for k in ["ys", "el"] + N.checks(part):
                    mg[k] = float(N.allow(part, k, m[k], m[k + "_sd"]))
                worst = min(mg, key=mg.get)
                ev["judge"].append(dict(day=t / H, worst=worst))
        if pol.u[2] < u0[2] - 1e-9:
            ev["cuts"].append(dict(day=t / H, worst=worst, comp3=float(lo[2] + pol.u[2] * (hi[2] - lo[2]))))
        return out

    pol.decide = decide
    on0 = r._on_coupons

    def on_coupons(t, lot, U, dens, defects):
        had = r.gate_t[r.GK["print"]]
        on0(t, lot, U, dens, defects)
        if had is None and r.gate_t[r.GK["print"]] is not None:
            U = np.asarray(U)
            i = int(np.where((dens >= part.density_min) & (defects < 0.12))[0][0])
            tru = tr.chain(U[i:i + 1])
            ev["d1"] = dict(day=t / H, comp3=float(lo[2] + U[i, 2] * (hi[2] - lo[2])), crack=float(tru["crack"][0]),
                            true_pass=bool(tru["dens"][0] >= part.density_min and tru["defects"][0] < 0.12))

    r._on_coupons = on_coupons
    dv0 = tr.design_values

    def dv(u, n=12):
        meas, true = dv0(u, n)
        t = tr.chain(u)
        p_eff = (100.0 - t["dens"]) * (1.0 - t["closure"])
        d = t["defects"]
        sd = dict(ys=8.0 + 3.0 * p_eff + 30.0 * d, el=0.4 + 5.0 * d + 0.6 * p_eff)
        by = {k: float(N.allow(part, k, t[k], sd[k])[0]) for k in ("ys", "el")}
        # the three-bar screen that admitted this process: its last passing bars set at the same design
        uu = np.asarray(u).reshape(-1)
        scr = [b for b in r.bars if b.get("full") and (b.get("margin") or -1) > 0 and np.allclose(b["u"], uu)]
        ev["dv"].append(dict(meas=meas, true=true, bind=min(by, key=by.get), sd_ys_true=float(sd["ys"][0]),
                             sd_ys_screen=scr[-1]["meas"]["ys_sd"] if scr else None))
        return meas, true

    tr.design_values = dv
    out = r.run(pol)
    ev.update(gates=out["gates_d"], counts=out["counts"], screen_passes=len(r.g2_cands))
    return ev


def start_crack():
    """The conventional lab's starting composition per part and its hot-cracking index (the twin's CALPHAD node)."""
    rows = []
    for pid, part in N.PARTS.items():
        r = E.Run(pid, "conventional", 0, 10)
        pol = P.ARMS["conventional"](r, 0)
        x = r.truth.phys(pol.u)
        crack = float(r.truth.calphad(pol.u[None, :])[0, 1])
        rows.append((pid, ", ".join(f"{n} {v:.3g}" for n, v in zip(part.x_names[:3], x[:3])), crack))
    return rows


def main(argv=None):
    argv = argv or []
    out = Path(argv[0]) if argv else OUT / "why_conventional_p6.md"
    S.apply()
    part = N.PARTS["P6-horn"]
    keep = part.needs
    res = {}
    for name, needs in VARIANTS:
        part.needs = needs
        res[name] = [trace("P6-horn", s) for s in range(24)]
    part.needs = keep
    med = lambda v: float(np.median(v)) if len(v) else float("nan")  # noqa: E731

    def mday(R, k):
        v = sorted(e["gates"][k] if e["gates"][k] is not None else np.inf for e in R)
        x = v[(len(v) - 1) // 2] * 0.5 + v[len(v) // 2] * 0.5
        return "not reached" if not np.isfinite(x) else f"{x:,.0f}"

    L = ["# The conventional lab on the P6 horn: a late print window, and more design-value failures with fewer "
         "checks\n",
         "**Simulated.** The conventional lab's 24 seeds of P6, traced under both sets of checks on the same engine "
         "(`python -m twin.parts6.why_conv`). The conventional arm has no Gaussian process, so its runs repeat bit for "
         "bit on any machine; the rows with the checks as reported reproduce 4cd5c94's log, and those with thread "
         "3's reproduce this rerun's.\n",
         "| | " + " | ".join(n for n, _ in VARIANTS) + " |", "|---|" + "---|" * len(VARIANTS)]

    def row(label, f):
        L.append(f"| {label} | " + " | ".join(f(res[n]) for n, _ in VARIANTS) + " |")

    row("D1 print window, median day (seeds reaching)", lambda R: f"{mday(R, 'D1')} ({sum(e['d1'] is not None for e in R)}/24)")
    row("first cut in copper, median day", lambda R: f"{med([e['cuts'][0]['day'] for e in R if e['cuts']]):,.0f}")
    row("judgments of a bars set before D1, by their worst check", lambda R: ", ".join(
        f"{k} {v}" for k, v in collections.Counter(j["worst"] for e in R for j in e["judge"]
                                                   if e["d1"] is None or j["day"] <= e["d1"]["day"]).most_common()))
    row("copper cuts, by the worst check of the judgment that made them", lambda R: ", ".join(
        f"{k} {v}" for k, v in collections.Counter(c["worst"] for e in R for c in e["cuts"]).most_common()))
    row("Cu (wt%) of the coupon that opened D1: seeds", lambda R: ", ".join(
        f"{k:.2f}: {v}" for k, v in sorted(collections.Counter(round(e["d1"]["comp3"], 2) for e in R if e["d1"]).items())))
    row("D1 opened by a coupon that truly passes", lambda R: f"{sum(e['d1']['true_pass'] for e in R if e['d1'])} of "
        f"{sum(e['d1'] is not None for e in R)}")
    row("D2 coupon screen, median day (seeds)", lambda R: f"{mday(R, 'D2')} ({sum(e['gates']['D2'] is not None for e in R)}/24)")
    row("full bars sets in five years, median", lambda R: f"{med([e['counts']['bars_full'] for e in R]):.0f}")
    row("screen passes (candidates), median", lambda R: f"{med([e['screen_passes'] for e in R]):.0f}")
    row("first articles, median", lambda R: f"{med([e['counts']['fa'] for e in R]):.1f}")
    row("qualification programs started, median", lambda R: f"{med([e['counts']['programs'] for e in R]):.0f}")
    row("design-value checks (G3), all seeds", lambda R: f"{sum(len(e['dv']) for e in R)}")
    row("of which failed", lambda R: f"{sum(x['meas'] <= 0 for e in R for x in e['dv'])} "
        f"({sum(x['meas'] <= 0 for e in R for x in e['dv']) / max(1, sum(len(e['dv']) for e in R)):.0%})")
    row("design values failed per campaign, median", lambda R: f"{med([sum(x['meas'] <= 0 for x in e['dv']) for e in R]):.0f}")
    row("failed: the true G3 margin is also below zero", lambda R: f"{sum(x['meas'] <= 0 and x['true'] <= 0 for e in R for x in e['dv'])}")
    row("failed: true binding check (yield / elongation)", lambda R: " / ".join(
        str(sum(x["meas"] <= 0 and x["bind"] == k for e in R for x in e["dv"])) for k in ("ys", "el")))
    row("failed: median true G3 margin", lambda R: f"{med([x['true'] for e in R for x in e['dv'] if x['meas'] <= 0]):+.3f}")
    row("failed: yield's standard deviation, three-bar screen against the truth (median, MPa)", lambda R: (
        f"{med([x['sd_ys_screen'] for e in R for x in e['dv'] if x['meas'] <= 0 and x['sd_ys_screen'] is not None]):.1f}"
        f" against {med([x['sd_ys_true'] for e in R for x in e['dv'] if x['meas'] <= 0]):.1f}"))
    row("G3 design values in hand (seeds)", lambda R: f"{mday(R, 'G3')} ({sum(e['gates']['G3'] is not None for e in R)}/24)")
    row("G5 approved (seeds)", lambda R: f"{mday(R, 'G5')} ({sum(e['gates']['G5'] is not None for e in R)}/24)")
    L.append("")
    L.append("**The conventional lab's starting composition and its hot-cracking index** (the twin's CALPHAD node; the "
             "print window needs a defect index below 0.12, and the defect index is about 0.85 x the crack index at "
             "the window's top energy):\n")
    L.append("| Part | Start (the specification midpoint of the design range) | Crack index |")
    L.append("|---|---|---|")
    for pid, comp, c in start_crack():
        L.append(f"| {pid} | {comp} | {c:.2f} |")
    L.append("")
    out.write_text("\n".join(L) + "\n")
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1:])
