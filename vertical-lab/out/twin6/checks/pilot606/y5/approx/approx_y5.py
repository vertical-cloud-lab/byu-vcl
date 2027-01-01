"""PR 606, five years (2027-01-01): read the approximation's check ``approx1`` and say whether ``fit_max`` may be used.
Everything is simulated; nothing here has been run on approx1's runs yet (they have not been dispatched).

    cd vertical-lab
    python out/twin6/checks/pilot606/y5/approx/approx_y5.py SRC [SRC ...] [--out DIR]
    python out/twin6/checks/pilot606/y5/approx/approx_y5.py selftest

``SRC``: the ``collected_PACK.json`` files of the dispatches that finished approx1's runs (in each pack's artifact
``stage2rec-PACK``; ``jobs_s2.py collect``), or run directories (``jobs606.collect`` reads them).

**The check** (y5/README.md, fixed before any run). approx1 runs the automated lab for one year with the cap scaled
down to ``fit_max=100`` against the same year exact (``fit_max=0``), paired by seed: ``gpbo7``, ``gpbo7_cal`` and
``bofn7``, seeds 0-31 each (first drafted as 16, 16 and 4 pairs at ``fit_max=150``, which passed a harmless cap 3-7 % of
the time; y5/README.md section 4). The models pass 100 rows at about days 200-250 and reach 464-591 by day 365 (stage 0),
so each fit sees 17-22 % of the rows by the year's end: the share ``fit_max=1000`` leaves at year 5 (1,000 of
4,400-5,900, 17-23 %), from fewer rows (about 25 hyperparameters from 100 rows: noisier fits), for 115-165 days rather
than about 1,300 (the review of 2027-01-01, finding 2, which proposed the 100). It tests the cap's share and noisy fits;
the cap at year 5's sizes needs the model-level audit of y5/README.md section 4.

**Three outcomes** for each of the three planners, on the paired mean difference (capped minus exact) in **B at day
365** (the true utility of the best new aluminum alloy tested by then), margin **0.02**, one-sided (non-inferiority: only
harm matters; the review's finding 2): ``pass`` (the one-sided 95 % lower bound is above -0.02); ``harm`` (the one-sided
95 % upper bound is below -0.02: the 90 % interval lies wholly below the margin); ``inconclusive`` (anything else);
``incomplete`` if a run is missing or failed (rerun it; not a fail). R at day 365 (part 2's recommendation, true
utility) and B at days 240 and 300 are reported beside it, not tested. Overall: ``pass`` if every planner passes (the
dispatch's ``fit_max`` becomes ``1000``, with the model-level audit of y5/README.md section 4 at each readout); ``harm``
if any planner shows harm (``0``: every gated run carries on exact); otherwise ``inconclusive`` or ``incomplete``, which
Sterling decides (more pairs, the model-level check), not an automatic fall-back to exact fits. Exit 0, 1, 2 and 3
respectively (the three planners' verdict; ``saasbo7``'s is below). With 32 pairs a harmless cap passes all three planners 99 % of the time at a paired spread of 0.025,
94 % at 0.03, 50 % at 0.045 and 19 % at 0.06 (simulated; equivalence, as first drafted: 98, 88, 20 and 1 %).

**SAASBO** (added 2027-01-01, before any run; Sterling: ``fit_max=1000`` would also reach ``saasbo7``'s four NUTS
fits, so test it): 32 more pairs, seeds 0-31, under the same rule and margin. Its outcome decides ``saasbo7`` alone
and is left out of the overall verdict, which stays the three planners' (``OVERALL``): if ``saasbo7`` does not pass
(harm or inconclusive), it runs with ``fit_max=0`` whatever the others' verdict (the dispatch's ``tuning`` gains
``exact=saasbo7`` beside ``fit_max=1000``; stage2/jobs_s2.py ``FIT_EXACT``, y5/orc ``FIT_EXACT``); incomplete: rerun
and read again. If the overall verdict is harm, every run, ``saasbo7``'s included, carries on exact anyway.

**Why +-0.02.** Proposed before any run (Sterling to confirm): two thirds of the paired spread of B between any two
automated methods in year 1 (0.029; y5/analysis/analysis_y5.md section 5), so an approximation that passes moves B by
less than what separates a weak method from a strong one. With 32 pairs the half-width is about 0.0075 if the pairs
differ by 0.025, as two runs of one method whose picks part ways do (0.011 with 16, 0.029 with 4).
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PILOT = HERE.parents[1]
MARGIN_B = 0.02
PLAN = {"gpbo7": range(32), "gpbo7_cal": range(32), "bofn7": range(32),   # 32 pairs each (y5/README.md section 4)
        "saasbo7": range(32)}                                             # added 2027-01-01 (module docstring)
OVERALL = ("gpbo7", "gpbo7_cal", "bofn7")          # the campaign's fit_max; saasbo7's outcome decides saasbo7 alone
CAPS = (100, 0)                                    # fit_max=100 against exact (review finding 2)
NAME = re.compile(r"^vertical_(?P<pol>[a-z0-9_]+?)_s(?P<seed>\d+)_d365_fm(?P<m>\d+)$")
T90 = {0.90: 1.645, 0.95: 1.96}


def _t95(df):
    """The t quantile at 0.95 (one-sided 5 %), for df >= 1."""
    table = {1: 6.314, 2: 2.920, 3: 2.353, 4: 2.132, 5: 2.015, 6: 1.943, 7: 1.895, 8: 1.860, 9: 1.833, 10: 1.812,
             11: 1.796, 12: 1.782, 13: 1.771, 14: 1.761, 15: 1.753, 20: 1.725, 30: 1.697}
    if df in table:
        return table[df]
    k = max(x for x in table if x <= df)
    return table[k]


def tost(diffs, margin):
    """Paired one-sided bounds at 95 % (the 90 % interval): (mean, low, high, noninferior: low above -margin;
    equivalent: the interval within +-margin, the first draft's rule, reported only)."""
    k = len(diffs)
    if k < 2:
        return None
    m = sum(diffs) / k
    sd = math.sqrt(sum((x - m) ** 2 for x in diffs) / (k - 1))
    h = _t95(k - 1) * sd / math.sqrt(k)
    return dict(n=k, mean=m, sd=sd, lo=m - h, hi=m + h, noninferior=(m - h > -margin),
                equivalent=(m - h > -margin and m + h < margin))


def _at(rec, day, key):
    for x in rec or []:
        if x and abs(float(x.get("day", -1)) - day) < 1e-6:
            if key == "B":
                return x.get("best_true")
            r = x.get("rec") or {}
            return r.get("true")
    return None


def load(srcs):
    recs = []
    for s in srcs:
        p = Path(s)
        if p.is_dir():
            sys.path.insert(0, str(PILOT))
            import jobs606 as J6                    # noqa: E402
            recs += J6.collect(p)
        else:
            d = json.loads(p.read_text())
            recs += d if isinstance(d, list) else [d]
    out = {}
    for r in recs:
        m = NAME.match(r.get("name") or "")
        if not m:
            continue
        al = (r.get("campaigns") or {}).get("flaime_al") or {}
        rec = al.get("rec") or []
        B = _at(rec, 365.0, "B")
        if B is None:
            B = al.get("best_new")
        out[(m["pol"], int(m["seed"]), int(m["m"]))] = dict(
            B365=B, R365=_at(rec, 365.0, "R"), B240=_at(rec, 240.0, "B"), B300=_at(rec, 300.0, "B"),
            cpu_h=(r.get("cpu_run_s") or 0.0) / 3600.0)
    return out


def outcome(t, missing, margin=MARGIN_B):
    """One planner's outcome: pass, harm, inconclusive or incomplete (module docstring)."""
    if missing or not t:
        return "incomplete"
    if t["noninferior"]:
        return "pass"
    if t["hi"] < -margin:
        return "harm"
    return "inconclusive"


def overall(outs):
    o = list(outs)
    if o and all(x == "pass" for x in o):
        return "pass"
    if "harm" in o:
        return "harm"
    if "incomplete" in o:
        return "incomplete"
    return "inconclusive"


ACTION = {"pass": "passed: resume with tuning fit_max=1000 (the model-level audit then runs at each readout)",
          "harm": "harm: resume with tuning fit_max=0 (exact fits throughout)",
          "inconclusive": "inconclusive: Sterling decides (more pairs, or the model-level check); not an automatic "
                          "fall-back to exact fits",
          "incomplete": "incomplete: a run is missing or failed; rerun it and read again"}
EXIT = {"pass": 0, "harm": 1, "inconclusive": 2, "incomplete": 3}
SAAS_ACTION = {"pass": "saasbo7 passed: it follows the campaign's fit_max",
               "harm": "saasbo7 did not pass (harm): it runs with fit_max=0 (tuning exact=saasbo7 beside fit_max=1000)",
               "inconclusive": "saasbo7 did not pass (inconclusive): it runs with fit_max=0 (tuning exact=saasbo7 beside "
                               "fit_max=1000)",
               "incomplete": "saasbo7 incomplete: rerun its missing runs and read again"}


def overall_of(res):
    """The campaign's verdict: the three planners' (``OVERALL``), not saasbo7's."""
    return overall(res[p]["outcome"] for p in OVERALL if p in res)


def exact_list(res):
    """The methods to keep exact beside ``fit_max=1000``: saasbo7 unless it passed (module docstring)."""
    r = res.get("saasbo7")
    return ["saasbo7"] if r and r["outcome"] in ("harm", "inconclusive") else []


def verdict(runs):
    res, ok = {}, True
    for pol, seeds in PLAN.items():
        pairs, missing = [], []
        for s in seeds:
            a, b = runs.get((pol, s, CAPS[0])), runs.get((pol, s, CAPS[1]))
            if not a or not b or a["B365"] is None or b["B365"] is None:
                missing.append(s)
                continue
            pairs.append((s, a, b))
        t = tost([a["B365"] - b["B365"] for _, a, b in pairs], MARGIN_B)
        rr = [a["R365"] - b["R365"] for _, a, b in pairs if a["R365"] is not None and b["R365"] is not None]
        r_t = tost(rr, MARGIN_B)
        passed = bool(t and t["noninferior"] and not missing)
        if pol in OVERALL:                          # saasbo7's outcome decides saasbo7 alone
            ok &= passed
        res[pol] = dict(pairs=len(pairs), missing=missing, B365=t, R365=r_t, passed=passed, outcome=outcome(t, missing),
                        B240=[round(a["B240"] - b["B240"], 4) for _, a, b in pairs
                              if a["B240"] is not None and b["B240"] is not None],
                        B300=[round(a["B300"] - b["B300"], 4) for _, a, b in pairs
                              if a["B300"] is not None and b["B300"] is not None],
                        cpu_h=[round(a["cpu_h"], 2) for _, a, _ in pairs], cpu_h_exact=[round(b["cpu_h"], 2)
                                                                                for _, _, b in pairs])
    return ok, res


def report(ok, res):
    o = overall_of(res)
    L = ["# approx1: the approximation's check (simulated)", "",
         f"**Verdict: {ACTION[o]}** (B at day 365, capped minus exact: pass if the one-sided 95 % lower bound is "
         f"above -{MARGIN_B}, harm if the upper bound is below it; `gpbo7`, `gpbo7_cal` and `bofn7`)", ""]
    if "saasbo7" in res:
        L += [f"**SAASBO: {SAAS_ACTION[res['saasbo7']['outcome']]}.**", ""]
    L += [
         "| Planner | Pairs | Missing | B at 365: mean [90 % interval] | R at 365: mean [90 % interval] | Outcome |",
         "|---|---|---|---|---|---|"]
    for pol, r in res.items():
        b, rr = r["B365"], r["R365"]
        fb = f"{b['mean']:+.4f} [{b['lo']:+.4f}, {b['hi']:+.4f}]" if b else "n/a"
        fr = f"{rr['mean']:+.4f} [{rr['lo']:+.4f}, {rr['hi']:+.4f}]" if rr else "n/a"
        L.append(f"| `{pol}` | {r['pairs']} | {', '.join(map(str, r['missing'])) or '-'} | {fb} | {fr} | "
                 f"{r['outcome']} |")
    return "\n".join(L) + "\n"


def selftest():
    import random
    rng = random.Random(0)
    runs = {}
    for pol, seeds in PLAN.items():
        for s in seeds:
            base = 0.85 + rng.gauss(0, 0.02)
            for m in CAPS:
                runs[(pol, s, m)] = dict(B365=base + (rng.gauss(0, 0.006) if m else 0.0), R365=base - 0.05,
                                         B240=base - 0.1, B300=base - 0.05, cpu_h=1.0)
    ok, res = verdict(runs)
    assert ok, res
    assert overall_of(res) == "pass" and exact_list(res) == []
    for s in PLAN["saasbo7"]:                                   # saasbo7 harmed alone: only saasbo7 goes exact
        runs[("saasbo7", s, CAPS[0])]["B365"] -= 0.05
    _, r4 = verdict(runs)
    assert r4["saasbo7"]["outcome"] == "harm" and overall_of(r4) == "pass" and exact_list(r4) == ["saasbo7"]
    for s in PLAN["saasbo7"]:
        runs[("saasbo7", s, CAPS[0])]["B365"] += 0.05
    for s in PLAN["bofn7"]:
        runs[("bofn7", s, CAPS[0])]["B365"] -= 0.05            # a real shift: must fail
    ok2, _ = verdict(runs)
    assert not ok2
    _, res2 = verdict(runs)
    assert res2["bofn7"]["outcome"] == "harm" and overall_of(res2) == "harm"
    del runs[("gpbo7", 3, 0)]
    _, res3 = verdict(runs)
    assert res3["gpbo7"]["missing"] == [3] and not res3["gpbo7"]["passed"] and res3["gpbo7"]["outcome"] == "incomplete"
    # a noisy, harmless planner: neither equivalence nor harm shown
    t = tost([0.03, -0.04, 0.05, -0.03], MARGIN_B)
    assert outcome(t, []) == "inconclusive" and overall(["pass", "inconclusive", "pass"]) == "inconclusive"
    # a cap that helps by more than the margin passes (one-sided: only harm matters), though it is not equivalence
    t = tost([0.03 + 0.002 * (i % 3) for i in range(32)], MARGIN_B)
    assert outcome(t, []) == "pass" and not t["equivalent"]
    print("selftest ok")


def main(argv):
    if argv and argv[0] == "selftest":
        return selftest()
    out = HERE
    if "--out" in argv:
        i = argv.index("--out")
        out = Path(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    runs = load(argv)
    ok, res = verdict(runs)
    out.mkdir(parents=True, exist_ok=True)
    o = overall_of(res)
    (out / "approx_y5.json").write_text(json.dumps(dict(passed=ok, outcome=o, action=ACTION[o], margin_B=MARGIN_B,
                                                        exact=exact_list(res), planners=res), indent=1))
    (out / "approx_y5.md").write_text(report(ok, res))
    print(report(ok, res))
    return EXIT[o]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]) or 0)
