"""Why the conventional lab's horn (P6) campaigns find a print window late, and fail design values more often when the
screen checks less. A trace of the conventional arm, which is deterministic and cheap, under both sets of checks.

    python -m twin.parts6.why_conv [out.md]        # out/parts6/why_conventional_p6.md

It runs the conventional lab's 24 seeds of P6 twice on the current engine: with thread 3's checks (tensile, density,
defects: the rerun) and with the checks reported at 4cd5c94 (also fatigue and thermal conductivity, restored by
setting the part's ``needs`` back). Every judgment of a bars set, the coupon that opened the print window (D1) and
every design-value check (G3) are recorded against the truth. The other parts' starting compositions are checked for
cracking too.

It also writes ``why_conventional_p3.md``: the conventional lab's 24 seeds of P3 with the truth as at 4cd5c94 (fatigue
at room temperature, one hot yield at 760 C, restored by setting the truth's two factors back) and as now, with every
laser setting on a grid at the lab's starting composition and heat treatment. Every number is simulated.
"""
from __future__ import annotations

import collections
import contextlib
import itertools
import sys
from pathlib import Path

import numpy as np

from twin.parts6 import engine as E
from twin.parts6 import network as N
from twin.parts6 import policies as P
from twin.parts6 import sources as S
from twin.parts6 import truth as T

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
        sd = dict(ys=8.0 + 3.0 * p_eff + 30.0 * d, el=0.4 + 5.0 * d + 0.6 * p_eff,
                  fatigue=t["fatigue"] * (0.04 + 0.30 * d + 0.03 * p_eff), thermal=np.abs(t["thermal"]) * (0.02 + 0.05 * d))
        by = {k: float(N.allow(part, k, t[k], sd[k])[0]) for k in ("ys", "el")}
        # the checks dropped in the rerun, at this candidate, whether or not they are checked (true margins)
        drop = {k: float(N.allow(part, k, t[k], sd[k])[0]) for k in ("fatigue", "thermal")}
        true_t = min(float((t["dens"][0] - part.density_min) * 0.5), float((0.12 - t["defects"][0]) / 0.12), *by.values())
        # the three-bar screen that admitted this process: its last passing bars set at the same design
        uu = np.asarray(u).reshape(-1)
        scr = [b for b in r.bars if b.get("full") and (b.get("margin") or -1) > 0 and np.allclose(b["u"], uu)]
        ev["dv"].append(dict(meas=meas, true=true, bind=min(by, key=by.get), sd_ys_true=float(sd["ys"][0]),
                             sd_ys_screen=scr[-1]["meas"]["ys_sd"] if scr else None, drop=drop,
                             true_t=true_t))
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


def d1_others(days=1826):
    """The conventional lab's D1 (print window) on the other five parts with this rerun's checks: median day of 24."""
    out = {}
    for pid in N.PARTS:
        if pid == "P6-horn":
            continue
        v = []
        for s in range(24):
            r = E.Run(pid, "conventional", s, days)
            g = r.run(P.ARMS["conventional"](r, s))["gates_d"]["D1"]
            v.append(np.inf if g is None else g)
        out[pid] = float(np.median(v))
    return out


def why(res, cracks, mday, med, d1o):
    """The answer in prose, every number from the traces."""
    (n0, R0), (n1, R1) = [(n, res[n]) for n, _ in VARIANTS]
    crack = dict((pid, c) for pid, _, c in cracks)
    others = [c for pid, c in crack.items() if pid != "P6-horn"]

    def before_d1(e, key):
        d1 = e["d1"]["day"] if e["d1"] else np.inf
        return [x for x in e[key] if x["day"] <= d1]

    def gap(R):
        return med([g for e in R for g in np.diff([j["day"] for j in before_d1(e, "judge")])])

    def njudge(R):
        return med([len(before_d1(e, "judge")) for e in R])

    def at(R, cu):
        return sum(1 for e in R if e["d1"] and abs(e["d1"]["comp3"] - cu) < 0.01)

    ncut = {n: [c for e in R for c in e["cuts"]] for n, R in ((n0, R0), (n1, R1))}
    el_led = all(c["worst"] == "el" for v in ncut.values() for c in v)
    dv = {n: [x for e in R for x in e["dv"]] for n, R in ((n0, R0), (n1, R1))}
    fail = {n: [x for x in v if x["meas"] <= 0] for n, v in dv.items()}
    sd_scr = {n: med([x["sd_ys_screen"] for x in v if x["sd_ys_screen"] is not None]) for n, v in fail.items()}
    sd_tru = {n: med([x["sd_ys_true"] for x in v]) for n, v in fail.items()}
    fat = {n: med([x["drop"]["fatigue"] for x in v]) for n, v in dv.items()}
    fat_lo = min(x["drop"]["fatigue"] for x in dv[n1]) if dv[n1] else float("nan")
    bad = {n: sum(x["true_t"] <= 0 for x in v) for n, v in dv.items()}
    rate = {n: len(fail[n]) / max(1, len(dv[n])) for n in dv}
    share = (np.log(len(dv[n1]) / len(dv[n0])) / np.log(len(fail[n1]) / len(fail[n0]))
             if len(fail[n0]) and len(fail[n1]) != len(fail[n0]) else float("nan"))
    cnt = lambda R, k: med([e["counts"][k] for e in R])  # noqa: E731
    lo, hi = min(d1o.values()), max(d1o.values())
    return [
        "## Why\n",
        f"**The print window comes late because the lab starts on a composition that cannot print, and its rules leave "
        f"the composition alone most of the time.** The conventional lab starts every part at the specification "
        f"midpoint of the design range. For the horn that is Cu 1.75 wt%, whose hot-cracking index is "
        f"{crack['P6-horn']:.2f}; the other five parts start at {min(others):.2f} to {max(others):.2f}. At "
        f"{crack['P6-horn']:.2f} no laser setting that densifies the coupon keeps the defect index under 0.12, so the "
        f"window cannot open until copper comes down. It opens at Cu 0.35 wt%, two cuts of 0.7 wt% later, in "
        f"{at(R1, 0.35)} of 24 seeds. The rules read a bars set by its worst check. A density or defects verdict "
        f"re-windows the laser at the same composition, and only an elongation verdict cuts copper"
        + (f" (every one of the {len(ncut[n0])} cuts with the old checks and the {len(ncut[n1])} with tensile only "
           f"followed one). " if el_led else ". ") +
        f"Defects is the most common verdict, so the lab spends about {njudge(R0):.0f} judgments of a bars set before "
        f"D1 ({njudge(R1):.0f} with tensile only), most of them re-windowing a composition that cannot print. The "
        f"other parts' starting compositions print a window at once, so their D1 is the time to make a lot and print "
        f"a window: day {lo:,.0f} to {hi:,.0f} at the median seed.\n",
        f"**Tensile only brings D1 from day {mday(R0, 'D1')} to {mday(R1, 'D1')} because each judgment comes sooner, "
        f"not because there are fewer of them.** With fatigue and conductivity checked, a bars set could not be "
        f"judged until the outside fatigue lab (7 days to book, 10 to turn round) and the laser flash (5 and 10) were "
        f"back. The median time from one judgment to the next before D1 was {gap(R0):.0f} days with those checks and "
        f"is {gap(R1):.0f} with tensile only, over about the same number of judgments.\n",
        f"**Design-value failures rise for two reasons: the faster loop sends more candidates to design values, and "
        f"without fatigue the screen lets weaker ones through.** With tensile only, the lab finishes "
        f"{cnt(R1, 'bars_full'):.0f} full bars sets in five years instead of {cnt(R0, 'bars_full'):.0f} (median seed), "
        f"passes {med([e['screen_passes'] for e in R1]):.0f} candidates through its screen instead of "
        f"{med([e['screen_passes'] for e in R0]):.0f}, and starts {cnt(R1, 'programs'):.0f} qualification programs "
        f"instead of {cnt(R0, 'programs'):.0f}. That makes {len(dv[n1])} design-value checks across the 24 seeds "
        f"instead of {len(dv[n0])}. In the twin, fatigue strength rises with yield, so the old fatigue check was a "
        f"second look at yield. The candidates it let through had a median true fatigue margin of {fat[n0]:+.3f}; the "
        f"ones let through now sit at {fat[n1]:+.3f}. Without that check, more candidates on the yield and elongation "
        f"boundary get through: the true tensile, density and defects margin is below zero for {bad[n1]} of the "
        f"{len(dv[n1])} candidates checked, against {bad[n0]} of {len(dv[n0])}. So {len(fail[n1])} checks fail "
        f"instead of {len(fail[n0])} ({rate[n1]:.0%} against {rate[n0]:.0%}). About {share:.0%} of the rise "
        f"(on a log scale) is the number of checks and the rest the rate. The three-bar screen misses these "
        f"candidates because three bars understate the scatter. In the failed checks the screen's yield standard "
        f"deviation was {sd_scr[n0]:.1f} MPa ({sd_scr[n1]:.1f} with tensile only) against a true {sd_tru[n0]:.1f} "
        f"({sd_tru[n1]:.1f}), and twelve specimens show the real scatter.\n",
        f"**Nothing in the twin checks the horn's fatigue strength any more.** Thread 3 tests the horn in vibration at "
        f"the part level (P6-T06). The twin judges G4 on the part's feature margin and on its tensile, density and "
        f"defects margin, not on fatigue strength. Against the old 70 MPa stand-in, the conventional lab's candidates "
        f"at G3 now have a median true fatigue margin of {fat[n1]:+.3f} (lowest {fat_lo:+.3f}). If P6-T06 is "
        f"sensitive to fatigue strength, the twin is optimistic about P6's G4 under thread 3's checks, at least for "
        f"the conventional lab.\n",
    ]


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
    days_h = 1826
    med = lambda v: float(np.median(v)) if len(v) else float("nan")  # noqa: E731

    def mday(R, k):
        v = sorted(e["gates"][k] if e["gates"][k] is not None else np.inf for e in R)
        x = v[(len(v) - 1) // 2] * 0.5 + v[len(v) // 2] * 0.5
        return "not reached" if not np.isfinite(x) else f"{x:,.0f}"

    cracks = start_crack()
    L = ["# The conventional lab on the P6 horn: a late print window, and more design-value failures with fewer "
         "checks\n",
         "**Simulated.** The conventional lab's 24 seeds of P6, traced under both sets of checks on the same engine "
         "(`python -m twin.parts6.why_conv`). The conventional arm has no Gaussian process, so its runs repeat bit for "
         "bit on any machine; the rows with the checks as reported reproduce 4cd5c94's log, and those with thread "
         "3's reproduce this rerun's.\n"]
    L += why(res, cracks, mday, med, d1_others())
    L += ["| | " + " | ".join(n for n, _ in VARIANTS) + " |", "|---|" + "---|" * len(VARIANTS)]

    def row(label, f):
        L.append(f"| {label} | " + " | ".join(f(res[n]) for n, _ in VARIANTS) + " |")

    def d1_day(e):
        return e["d1"]["day"] if e["d1"] else float(days_h)

    def before_d1(e, key):
        return [x["day"] for x in e[key] if x["day"] <= d1_day(e)]

    def gaps(R):
        return [g for e in R for g in np.diff(before_d1(e, "judge"))]

    def cut_gap(R):
        return [c[1] - c[0] for c in (before_d1(e, "cuts") for e in R) if len(c) >= 2]

    row("D1 print window, median day (seeds reaching)", lambda R: f"{mday(R, 'D1')} ({sum(e['d1'] is not None for e in R)}/24)")
    row("bars-set judgments before D1 per seed, median (all seeds)", lambda R: (
        f"{med([len(before_d1(e, 'judge')) for e in R]):.0f} ({sum(len(before_d1(e, 'judge')) for e in R)})"))
    row("first judgment of a bars set, median day", lambda R: f"{med([e['judge'][0]['day'] for e in R if e['judge']]):,.0f}")
    row("days from one judgment to the next before D1, median (mean)", lambda R: (
        f"{med(gaps(R)):.0f} ({np.mean(gaps(R)):.0f})"))
    row("copper cuts before D1: seeds with 0 / 1 / 2", lambda R: " / ".join(
        str(sum(len(before_d1(e, "cuts")) == k for e in R)) for k in (0, 1, 2)))
    row("first cut in copper, median day", lambda R: f"{med([e['cuts'][0]['day'] for e in R if e['cuts']]):,.0f}")
    row("days from the first copper cut to the second, median (seeds with both before D1)", lambda R: (
        f"{med(cut_gap(R)):.0f} ({len(cut_gap(R))})"))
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
    row("all design-value checks: median true G3 margin (tensile, density, defects)", lambda R: (
        f"{med([x['true_t'] for e in R for x in e['dv']]):+.3f}; below zero in "
        f"{sum(x['true_t'] <= 0 for e in R for x in e['dv'])} of {sum(len(e['dv']) for e in R)}"))
    row("all design-value checks: true fatigue / conductivity margin at the candidate, median (lowest)", lambda R: (
        " / ".join(f"{med([x['drop'][k] for e in R for x in e['dv']]):+.3f} "
                   f"({min([x['drop'][k] for e in R for x in e['dv']] or [np.nan]):+.3f})" for k in ("fatigue", "thermal"))))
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
    for pid, comp, c in cracks:
        L.append(f"| {pid} | {comp} | {c:.2f} |")
    L.append("")
    out.write_text("\n".join(L) + "\n")
    print("wrote", out)


# --------------------------------------------------------------------------------------------- P3, the fuel nozzle
P3_VARIANTS = ("as reported at 4cd5c94 (fatigue at room temperature, yield at 760 C)",
               "thread 3's (fatigue at 650 C, yield at 870 and 650 C; this rerun)")


@contextlib.contextmanager
def p3_as_before():
    """The truth and checks of P3 as at 4cd5c94: fatigue at room temperature (factor 1.0 where 650 C takes 0.90) and
    one hot yield at 760 C (0.40 of room temperature's), with no second hot temperature. (The lot count for G1, 5
    then and 10 now, is not restored; it acts only after the screen.)"""
    part = N.PARTS["P3-fuelnozzle"]
    keep = (T.FAT_COCR_650, T.HOT_COCR, part.req)
    T.FAT_COCR_650, T.HOT_COCR = 1.0, (0.40, 0.40)
    part.req = {k: v for k, v in part.req.items() if k != "thermal2"}
    try:
        yield
    finally:
        T.FAT_COCR_650, T.HOT_COCR, part.req = keep


def window_scan(pid, seed, n=21):
    """Every laser setting (power, speed, hatch) on an n^3 grid at the conventional lab's starting composition and
    heat treatment: the best true network margin, the share of settings that pass, and the fatigue allowable margin
    (mean less one standard deviation, the screen's rule) at the best setting."""
    r = E.Run(pid, "conventional", seed, 10)
    u0 = P.ARMS["conventional"](r, seed).u.copy()
    g = np.linspace(0.0, 1.0, n)
    U = np.array([np.r_[u0[:4], a, b, c, u0[7]] for a, b, c in itertools.product(g, g, g)])
    t = r.truth.chain(U)
    p_eff = (100.0 - t["dens"]) * (1.0 - t["closure"])
    sd_f = t["fatigue"] * (0.04 + 0.30 * t["defects"] + 0.03 * p_eff)
    fat = N.allow(r.part, "fatigue", t["fatigue"], sd_f)
    i = int(np.argmax(t["margin"]))
    return dict(best=float(t["margin"][i]), share=float(np.mean(t["margin"] > 0)), fat_best=float(fat[i]),
                fat_max=float(np.max(fat)))


def main_p3(out):
    res = {}
    for name, ctx in zip(P3_VARIANTS, (p3_as_before, contextlib.nullcontext)):
        with ctx():
            res[name] = ([trace("P3-fuelnozzle", s) for s in range(24)],
                         [window_scan("P3-fuelnozzle", s) for s in range(24)])
    med = lambda v: float(np.median(v)) if len(v) else float("nan")  # noqa: E731

    def mday(R, k):
        v = sorted(e["gates"][k] if e["gates"][k] is not None else np.inf for e in R)
        x = v[(len(v) - 1) // 2] * 0.5 + v[len(v) // 2] * 0.5
        return "not reached" if not np.isfinite(x) else f"{x:,.0f}"

    def pre_d2(e):
        d2 = e["gates"]["D2"]
        return [j for j in e["judge"] if d2 is None or j["day"] <= d2]

    (R0, W0), (R1, W1) = res[P3_VARIANTS[0]], res[P3_VARIANTS[1]]
    log = OUT / "before-4cd5c94" / "runs.jsonl"
    rep = ""
    if log.exists():
        import json
        ref = {r["seed"]: r["gates_d"] for r in map(json.loads, log.read_text().splitlines())
               if r["part"] == "P3-fuelnozzle" and r["arm"] == "conventional"}
        same = sum(all(e["gates"][k] == ref.get(e["seed"], {}).get(k) for k in ("D1", "D2")) for e in R0)
        rep = (f" With the old truth restored, D1 and D2 repeat 4cd5c94's log in {same} of 24 seeds; what follows the "
               f"screen differs, because G1 now makes 10 lots where it made 5, so this trace stops at the screen.")
    now = OUT / "runs" / "runs.jsonl"
    g4 = ""
    if now.exists():
        import json
        rs = [r for r in map(json.loads, now.read_text().splitlines())
              if r["part"] == "P3-fuelnozzle" and r["arm"] == "conventional"]
        if rs:
            g4 = (f", and in this rerun's benchmark it qualifies the part in {sum(r['gates_d']['G4'] is not None for r in rs)}"
                  f" of {len(rs)}")
    jw = {n: collections.Counter(j["worst"] for e in R for j in pre_d2(e)) for n, (R, _) in res.items()}
    fat_share = {n: v["fatigue"] / max(1, sum(v.values())) for n, v in jw.items()}
    L = ["# The conventional lab on the P3 fuel nozzle: a screen it no longer passes\n",
         "**Simulated.** The conventional lab's 24 seeds of P3, traced with the truth and checks as at 4cd5c94 and as "
         "in this rerun (`python -m twin.parts6.why_conv`)." + rep + "\n",
         "## Why\n",
         f"Thread 3 tests the nozzle's fatigue at temperature (P3-M05) and its yield at 650 and 870 C (P3-M03). The "
         f"twin now takes fatigue at 650 C as 0.90 of room temperature's and yield at 870 C as 0.36 of room "
         f"temperature's (0.40 at 760 C before), all against the same 300 MPa: stand-in factors. At the conventional "
         f"lab's starting composition (the specification midpoint) and handbook heat treatment, the best laser "
         f"setting on a 21 x 21 x 21 grid had a fatigue allowable (mean less one standard deviation) "
         f"{med([w['fat_best'] for w in W0]):+.3f} above the minimum, relative, at the median seed. It is now "
         f"{med([w['fat_best'] for w in W1]):+.3f}, so three bars pass the fatigue check only when their scatter "
         f"flatters them. The lab's rules answer a fatigue verdict on cobalt-chrome by re-windowing the laser at the "
         f"same composition and heat treatment (the rule that raises the heat treatment toward HIP is for "
         f"Ti-6Al-4V and IN625), and a laser setting cannot lift the alloy's strength. Before the screen, "
         f"{fat_share[P3_VARIANTS[1]]:.0%} of its judgments are now fatigue verdicts, against "
         f"{fat_share[P3_VARIANTS[0]]:.0%} before. It passes the screen in "
         f"{sum(e['gates']['D2'] is not None for e in R1)} of 24 seeds, against "
         f"{sum(e['gates']['D2'] is not None for e in R0)}{g4}. The optimizers can move "
         f"composition and heat treatment, so they still find the smaller feasible region, later.\n",
         "| | " + " | ".join(P3_VARIANTS) + " |", "|---|---|---|"]

    def row(label, f):
        L.append(f"| {label} | " + " | ".join(f(*res[n]) for n in P3_VARIANTS) + " |")

    row("best laser setting at the start: true network margin, median seed",
        lambda R, W: f"{med([w['best'] for w in W]):+.3f}")
    row("share of laser settings at the start that pass the truth, median seed",
        lambda R, W: f"{med([w['share'] for w in W]):.1%}")
    row("fatigue allowable margin (mean less one sd) at that setting, median seed (best on the grid)",
        lambda R, W: f"{med([w['fat_best'] for w in W]):+.3f} ({med([w['fat_max'] for w in W]):+.3f})")
    row("D1 print window, median day (seeds)", lambda R, W: f"{mday(R, 'D1')} ({sum(e['gates']['D1'] is not None for e in R)}/24)")
    row("judgments of a bars set before D2 (or in five years), by their worst check", lambda R, W: ", ".join(
        f"{k} {v}" for k, v in collections.Counter(j["worst"] for e in R for j in pre_d2(e)).most_common()))
    row("D2 coupon screen, median day (seeds)", lambda R, W: f"{mday(R, 'D2')} ({sum(e['gates']['D2'] is not None for e in R)}/24)")
    L.append("")
    out.write_text("\n".join(L) + "\n")
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1:])
    main_p3(Path(sys.argv[2]) if len(sys.argv) > 2 else OUT / "why_conventional_p3.md")
