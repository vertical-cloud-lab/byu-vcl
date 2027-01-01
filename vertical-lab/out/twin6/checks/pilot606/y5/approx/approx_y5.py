"""PR 606, five years (2027-01-01): read the approximation's check ``approx1`` and say whether ``fit_max`` may be used.
Everything is simulated; nothing here has been run on approx1's runs yet (they have not been dispatched).

    cd vertical-lab
    python out/twin6/checks/pilot606/y5/approx/approx_y5.py SRC [SRC ...] [--out DIR]
    python out/twin6/checks/pilot606/y5/approx/approx_y5.py selftest

``SRC``: the ``collected_PACK.json`` files of the dispatches that finished approx1's runs (in each pack's artifact
``stage2rec-PACK``; ``jobs_s2.py collect``), or run directories (``jobs606.collect`` reads them).

**The check** (y5/README.md, fixed before any run). approx1 runs the automated lab for one year with the cap scaled
down to ``fit_max=150`` against the same year exact (``fit_max=0``), paired by seed: ``gpbo7`` and ``gpbo7_cal`` seeds
0-15, ``bofn7`` seeds 0-3. The models pass 150 rows at about day 200 and reach 410-463 by day 365, so about a third of
the rows feed each fit by the year's end, a harsher cut than 1,000 of about 4,500 at year 5, with noisier fits.

**It passes** if, for each of the three planners, the 90 % interval of the paired mean difference (capped minus exact)
in **B at day 365** (the true utility of the best new aluminum alloy tested by then) lies within **+-0.02**: two
one-sided tests at 5 % each, equivalence. R at day 365 (part 2's recommendation, true utility) and B at days 240 and
300 are reported beside it, not tested. A run that is missing or failed fails the check for its planner. If it passes,
the dispatch's ``fit_max`` becomes ``1000``; if not, ``0`` (every gated run carries on exact).

**Why +-0.02.** Proposed before any run (Sterling to confirm): two thirds of the paired spread of B between any two
automated methods in year 1 (0.029; y5/analysis/analysis_y5.md section 5), so an approximation that passes moves B by
less than what separates a weak method from a strong one, with 16 pairs able to show it (a half-width of about 0.011
if the pairs differ by 0.025, as two runs of one method whose picks part ways do).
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
PLAN = {"gpbo7": range(16), "gpbo7_cal": range(16), "bofn7": range(4)}
CAPS = (150, 0)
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
    """Paired equivalence at 90 %: (mean, low, high, equivalent)."""
    k = len(diffs)
    if k < 2:
        return None
    m = sum(diffs) / k
    sd = math.sqrt(sum((x - m) ** 2 for x in diffs) / (k - 1))
    h = _t95(k - 1) * sd / math.sqrt(k)
    return dict(n=k, mean=m, sd=sd, lo=m - h, hi=m + h, equivalent=(m - h > -margin and m + h < margin))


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
        passed = bool(t and t["equivalent"] and not missing)
        ok &= passed
        res[pol] = dict(pairs=len(pairs), missing=missing, B365=t, R365=r_t, passed=passed,
                        B240=[round(a["B240"] - b["B240"], 4) for _, a, b in pairs
                              if a["B240"] is not None and b["B240"] is not None],
                        B300=[round(a["B300"] - b["B300"], 4) for _, a, b in pairs
                              if a["B300"] is not None and b["B300"] is not None],
                        cpu_h=[round(a["cpu_h"], 2) for _, a, _ in pairs], cpu_h_exact=[round(b["cpu_h"], 2)
                                                                                for _, _, b in pairs])
    return ok, res


def report(ok, res):
    L = ["# approx1: the approximation's check (simulated)", "",
         f"**Verdict: {'passed: resume with tuning fit_max=1000' if ok else 'not passed: resume with tuning fit_max=0'}**"
         f" (B at day 365, capped minus exact, 90 % interval within +-{MARGIN_B})", "",
         "| Planner | Pairs | Missing | B at 365: mean [90 % interval] | R at 365: mean [90 % interval] | Passed |",
         "|---|---|---|---|---|---|"]
    for pol, r in res.items():
        b, rr = r["B365"], r["R365"]
        fb = f"{b['mean']:+.4f} [{b['lo']:+.4f}, {b['hi']:+.4f}]" if b else "n/a"
        fr = f"{rr['mean']:+.4f} [{rr['lo']:+.4f}, {rr['hi']:+.4f}]" if rr else "n/a"
        L.append(f"| `{pol}` | {r['pairs']} | {', '.join(map(str, r['missing'])) or '-'} | {fb} | {fr} | "
                 f"{'yes' if r['passed'] else 'no'} |")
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
    for s in PLAN["bofn7"]:
        runs[("bofn7", s, 150)]["B365"] -= 0.05                # a real shift: must fail
    ok2, _ = verdict(runs)
    assert not ok2
    del runs[("gpbo7", 3, 0)]
    _, res3 = verdict(runs)
    assert res3["gpbo7"]["missing"] == [3] and not res3["gpbo7"]["passed"]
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
    (out / "approx_y5.json").write_text(json.dumps(dict(passed=ok, margin_B=MARGIN_B, planners=res), indent=1))
    (out / "approx_y5.md").write_text(report(ok, res))
    print(report(ok, res))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]) or 0)
