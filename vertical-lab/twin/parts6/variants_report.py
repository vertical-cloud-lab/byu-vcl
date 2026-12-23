"""variants.md: issue 588's labeled variants beside the grid (``twin/parts6/variants.py`` runs them).

    python -m twin.parts6.variants report

Reads ``runs/runs.jsonl`` (the grid), ``runs/i1_pkgfn_tg.jsonl`` and its control ``runs/i1_pkgfn_runner.jsonl``,
``runs/e2_ten_years.jsonl`` and the relabel check's two files. Works on partial files (a checkpoint): a cell counts
the seeds that have finished, and the header says how many.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from twin.parts6 import report as R

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "out" / "parts6-beyond"
RUNS = OUT / "runs"
GATES = ("D1", "D2", "D3", "G1", "G2", "G3", "G4", "G5")
ARMS = ("pkgfn", "bofn", "gp", "conventional")
ALAB = {"pkgfn": "pKGFN", "bofn": "BOFN", "gp": "standard GP", "conventional": "conventional lab",
        "pkgfn_tg": "pKGFN, knowing a failed tensile stops the set"}
GLAB = {"D1": "print window", "D2": "coupon screen", "D3": "first article (FT-1)", "G1": "feedstock accepted",
        "G2": "process locked", "G3": "design values in hand", "G4": "part qualified",
        "G5": "approved for service"}
SKIP = {"cpu_s", "wall_s", "tag", "sources", "policy_stats", "at_draw_d"}


def _load(name):
    p = RUNS / name
    if not p.exists():
        return []
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]


def _by(rows):
    return {(r["part"], r["arm"], r["seed"]): r for r in rows}


def _cell(rows, g):
    if not rows:
        return "-"
    return R.cell(R.stats(rows, [g])[g])


def _d(r, g):
    v = r["gates_d"].get(g) if r else None
    return None if v is None else float(v)


def paired(A, B, g):
    """Pairs (same seed) of A against B at gate g: (pairs, changed, median change where both reached, reached only
    in A, only in B)."""
    n = ch = oa = ob = 0
    dd = []
    for k, a in A.items():
        b = B.get(k)
        if b is None:
            continue
        n += 1
        x, y = _d(a, g), _d(b, g)
        if x != y:
            ch += 1
        if x is not None and y is not None:
            dd.append(x - y)
        elif x is not None:
            oa += 1
        elif y is not None:
            ob += 1
    med = float(np.median(dd)) if dd else None
    return n, ch, med, oa, ob, len(dd)


def _pc(n, ch, med, oa, ob, nb):
    if not n:
        return "-"
    m = "-" if med is None else f"{med:+,.0f}"
    return f"{ch}/{n} changed; {m} d (both reached: {nb}); only here {oa}, only there {ob}"


def _sum(rows, k):
    return sum(int(r["counts"].get(k, 0)) for r in rows)


def _med(vals):
    v = [x for x in vals if x is not None]
    return None if not v else float(np.median(v))


def failures(rows):
    """Sums over the seeds: programs started, first articles (failed), design-value sets failed, qualification
    units failed; bars sets built, stopped after the tensile, run through."""
    if not rows:
        return None
    st = [r.get("policy_stats") or {} for r in rows]
    return dict(n=len(rows), programs=_sum(rows, "programs"), fa=_sum(rows, "fa"), fa_fail=_sum(rows, "fa_fail"),
                dv_fail=_sum(rows, "dv_fail"), qual_fail=_sum(rows, "qual_fail"), bars=_sum(rows, "bars"),
                bars_full=_sum(rows, "bars_full"), stopped=_sum(rows, "stopped"),
                stop_early=sum(s.get("stop_early", 0) for s in st) if all(st) else None,
                stop_mc=sum(s.get("stop_mc", 0) for s in st) if all(st) else None,
                best_true=_med([r.get("best_true_tested") for r in rows]),
                best_meas=_med([r.get("best_measured") for r in rows]),
                spend=_med([r.get("spend_total") for r in rows]))


def why(r):
    """Where a campaign stops short of G4, from its own record (I1)."""
    if r is None:
        return "-"
    g, c = r["gates_d"], r["counts"]
    if g.get("G4") is not None:
        return "qualified"
    bt, bm = r.get("best_true_tested"), r.get("best_measured")
    if g.get("D2") is None:
        if c["bars"] and c["stopped"] / c["bars"] >= 0.8:
            return f"stop rule: {c['stopped']} of {c['bars']} sets stop after the tensile"
        if bt is not None and bt > 0 and (bm is None or bm <= 0):
            pe, pt = r.get("pick_est"), r.get("pick_true")
            extra = f"; pickup estimate {pe:.4f} against the truth's {pt:.4f} wt% a reuse" if pe and pt else ""
            return f"screen short: best true margin {bt:+.3f}, measured {bm:+.3f}{extra}"
        return "no set with a positive true margin run through"
    if c.get("dv_fail"):
        return f"design values failed {c['dv_fail']} times"
    if c.get("fa_fail"):
        return f"first article failed {c['fa_fail']} times"
    return "time: still in qualification at the horizon"


def _f(x, fmt="{:,.0f}"):
    return "-" if x is None else fmt.format(x)


def fail_table(cols):
    """cols: [(label, rows)] -> markdown rows of the failure counts."""
    F = [(lab, failures(rows)) for lab, rows in cols]
    L = ["| Count, summed over the seeds | " + " | ".join(lab for lab, _ in F) + " |",
         "|---|" + "---|" * len(F)]

    def row(name, fn):
        L.append(f"| {name} | " + " | ".join("-" if f is None else fn(f) for _, f in F) + " |")
    row("seeds", lambda f: str(f["n"]))
    row("qualification programs started", lambda f: f"{f['programs']}")
    row("first articles (failed)", lambda f: f"{f['fa']} ({f['fa_fail']})")
    row("design-value sets failed (G3)", lambda f: f"{f['dv_fail']}")
    row("qualification units failed (G4)", lambda f: f"{f['qual_fail']}")
    row("bars sets built", lambda f: f"{f['bars']:,}")
    row("stopped after the tensile (pKGFN's rule)", lambda f: f"{f['stopped']:,}")
    row("run through to every check", lambda f: f"{f['bars_full']:,}")
    row("median seed: best true margin of a set run through", lambda f: _f(f["best_true"], "{:+.3f}"))
    row("median seed: best measured margin", lambda f: _f(f["best_meas"], "{:+.3f}"))
    row("median seed: spend", lambda f: R.money(f["spend"], 1e6, "M"))
    return "\n".join(L)


def gate_table(cols, gates=GATES):
    L = ["| Gate | " + " | ".join(lab for lab, _ in cols) + " |", "|---|" + "---|" * len(cols)]
    for g in gates:
        L.append(f"| {g} ({GLAB[g]}) | " + " | ".join(_cell(rows, g) for _, rows in cols) + " |")
    return "\n".join(L)


def _snap(r):
    s = dict(r["at_draw_d"])
    s.setdefault("part", r["part"])
    return s


def relabel_section():
    after, before = _by(_load("relabel.jsonl")), _by(_load("relabel_before.jsonl"))
    grid = _by(_load("runs.jsonl"))
    L = ["## Relabeling moves no result", "",
         "E2's and I3's labels are text the campaigns don't read (the one label the engine reads, `material`'s "
         "first word, decides HIP for the titanium and Inconel parts: I3's still begins with \"Ti\"). To show it, "
         "seed 0 of both parts ran in every arm on this commit and on `e64cc79`, the grid's code before the labels "
         "changed, on this runner. Every field of the report is compared except the run's tag, CPU and wall time, "
         "the sources' labels and pKGFN's new stop counters.", "",
         "| Part | Arm | Seed | this commit against `e64cc79` | against the grid's record (AVX-512 runner) |",
         "|---|---|---|---|---|"]
    for k in sorted(after, key=lambda k: (k[0], ARMS.index(k[1]) if k[1] in ARMS else 9, k[2])):
        a, b, g = after[k], before.get(k), grid.get(k)

        def same(x, y):
            if y is None:
                return "not run"
            d = [f for f in x if f not in SKIP and f != "best" and json.loads(json.dumps(x[f])) != y.get(f)]
            return "identical" if not d else "differs: " + ", ".join(d[:6])
        gd = same(a, g)
        if g is not None and gd != "identical":
            ga, gg = a["gates_d"], g["gates_d"]
            moved = [x for x in GATES if ga.get(x) != gg.get(x)]
            gd += f" (gates moved: {', '.join(moved) if moved else 'none'})"
        L.append(f"| {k[0]} | {ALAB[k[1]]} | {k[2]} | {same(a, b)} | {gd} |")
    return "\n".join(L)


def i1_section():
    grid = [r for r in _load("runs.jsonl") if r["part"] == "I1-interbody-cage" and r["arm"] == "pkgfn"]
    ctl, var = _load("i1_pkgfn_runner.jsonl"), _load("i1_pkgfn_tg.jsonl")
    G, C, V = (_by([dict(r, arm="x") for r in rows]) for rows in (grid, ctl, var))
    cols = [("pKGFN, the grid (AVX-512 runner)", grid), (f"pKGFN, this runner (control; {len(ctl)} seeds)", ctl),
            (f"variant, this runner ({len(var)} seeds)", var)]
    L = ["## I1: pKGFN whose acquisition knows a failed tensile stops the set", "",
         "In the grid, pKGFN's acquisition scored a candidate set by its expected improvement on the best measured "
         "margin over the network's samples, and counted improvement in samples where the set fails its tensile "
         "screen. Such a set stops after the tensile (`go_on`), gets no measured margin and leaves the best where "
         "it was. The variant (`policies.PKGFN_TG`) counts no improvement in those samples. It reads only the lab's "
         "own model and its own stop rule. Its streams are pKGFN's, so seed s pairs with pKGFN's seed s.", "",
         "### Every gate (median seed in bold, 25th-75th percentile; seeds reaching)", "", gate_table(cols), "",
         "### Paired change, seed by seed", "",
         "| Gate | variant against the control (the variant's effect) | the control against the grid (the machine's) "
         "| variant against the grid |", "|---|---|---|---|"]
    for g in GATES:
        L.append(f"| {g} | {_pc(*paired(V, C, g))} | {_pc(*paired(C, G, g))} | {_pc(*paired(V, G, g))} |")
    L += ["", "\"Only here\" counts the seeds that reach the gate in the first of the two and not the second.", "",
          "### Failures, and pKGFN's stop rule", "", fail_table(cols), "",
          "### Seed by seed", "",
          "| Seed | grid: D2, G4 | control: D2, G4 | variant: D2, G4 | control: stopped / built (clear fail, under 1 %) "
          "| variant: stopped / built (clear fail, under 1 %) | variant: share of samples gated | control: short of G4 "
          "because | variant: short of G4 because |", "|---|---|---|---|---|---|---|---|---|"]
    for s in range(12):
        k = ("I1-interbody-cage", "x", s)
        g, c, v = G.get(k), C.get(k), V.get(k)

        def two(r):
            return "-" if r is None else f"{R.fmt_d(_d(r, 'D2'))}, {R.fmt_d(_d(r, 'G4'))}"

        def stop(r):
            if r is None:
                return "-"
            ps = r.get("policy_stats") or {}
            return (f"{r['counts']['stopped']} / {r['counts']['bars']} ({ps.get('stop_early', '-')}, "
                    f"{ps.get('stop_mc', '-')})")
        ps = (v or {}).get("policy_stats") or {}
        sh = f"{ps['gated'] / ps['scored']:.0%}" if ps.get("scored") else "-"
        L.append(f"| {s} | {two(g)} | {two(c)} | {two(v)} | {stop(c)} | {stop(v)} | {sh} | {why(c)} | {why(v)} |")
    L += ["", "| Short of G4 because | grid | control | variant |", "|---|---|---|---|"]
    kinds = ("qualified", "stop rule", "screen short", "no set with", "design values", "first article", "time")
    for kd in kinds:
        L.append(f"| {kd} | " + " | ".join(str(sum(1 for r in rows if why(r).startswith(kd)))
                                          for rows in (grid, ctl, var)) + " |")
    dg = RUNS / "i1_reuse_diag.json"
    if dg.exists():
        D = json.loads(dg.read_text())
        L += ["", "### Is it the powder? Replays of eight campaigns", "",
              "pKGFN's tensile node reads a lot's oxygen as measured when the lot was made; the truth's tensile reads "
              "the build's, which rises with every reuse of the powder. If that gap drove the stalls, the sets that "
              "stop after their tensile would be on powder reused many times. `python -m twin.parts6.variants diag` "
              "replays four campaigns of each version (three that stall, one that qualifies) and reads every bars "
              "set (the replays give the same gate days as the runs above):", "",
              "| Version | Seed | G4 | sets stopped after the tensile | of them on fresh powder | mean reuses | build's "
              "oxygen over the lot's (wt%) | their elongation margin (median) | sets run through | of them on fresh "
              "powder | their elongation margin (median) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
        for d in D:
            st_, fu = d["stopped"] or {}, d["full"] or {}
            L.append(f"| {'control' if d['arm'] == 'pkgfn' else 'variant'} | {d['seed']} | {R.fmt_d(d['g4'])} | "
                     f"{st_.get('n', 0):,} | {st_.get('fresh_share', 0):.0%} | {st_.get('reuse_mean', 0):.2f} | "
                     f"{st_.get('d_ox_mean', 0):+.4f} | {st_.get('el_margin_median', 0):+.2f} | {fu.get('n', 0):,} | "
                     f"{fu.get('fresh_share', 0):.0%} | {fu.get('el_margin_median', 0):+.2f} |")
    return "\n".join(L)


def e2_section():
    grid = [r for r in _load("runs.jsonl") if r["part"] == "E2-cooled-vane"]
    ten = _load("e2_ten_years.jsonl")
    L = ["## E2: the same campaigns over ten years", "",
         "Each campaign runs 3,652 days. It is the five-year campaign until day 1,826 (breakdowns past that day "
         "come from each station's own stream, `engine.DRAW_D`), and it keeps the report a five-year run gives "
         "(`at_draw_d`). Every requirement is the grid's: rupture life at 900 C and 200 MPa of at least 500 h, as "
         "the mean less one standard deviation over three lots with the lot effect, and thread 3's specimen counts "
         "and G5 rows. As in the grid, a campaign reports D1 and D2 when first reached and every later gate from "
         "the one process that got furthest (`engine.gates_of_furthest`), so where a process locked after year five "
         "gets further than the earlier ones, its D3-G2 days replace theirs: that is why those gates \"change\" "
         "between day 1,826 and ten years.", ""]
    five = _by(_load("relabel.jsonl"))
    chk = []
    for r in ten:
        f = five.get((r["part"], r["arm"], r["seed"]))
        if f is None:
            continue
        sn = _snap(r)
        d = [k for k in f if k not in SKIP and json.loads(json.dumps(f[k])) != sn.get(k)]
        chk.append(f"{ALAB[r['arm']]} seed {r['seed']}: " + ("identical" if not d else "differs in " + ", ".join(d)))
    if chk:
        L += ["**Check of the mechanism:** the ten-year run's report at day 1,826 against a five-year run of the same "
              "code on this runner (the relabel check's seed 0): " + "; ".join(chk) + ".", ""]
    L += ["### Seeds reaching G4 and G5", "",
          "| Arm | seeds run | G4: the grid, 5 years | G4: day 1,826 here | G4: 10 years | G5: the grid, 5 years "
          "| G5: day 1,826 here | G5: 10 years |", "|---|---|---|---|---|---|---|---|"]
    for a in ARMS:
        gr = [r for r in grid if r["arm"] == a]
        tr = [r for r in ten if r["arm"] == a]
        sn = [_snap(r) for r in tr]

        def n(rows, g):
            return f"{sum(1 for r in rows if _d(r, g) is not None)}/{len(rows)}" if rows else "-"
        L.append(f"| {ALAB[a]} | {len(tr)} | {n(gr, 'G4')} | {n(sn, 'G4')} | {n(tr, 'G4')} | {n(gr, 'G5')} | "
                 f"{n(sn, 'G5')} | {n(tr, 'G5')} |")
    L += ["", "### Seed by seed: G4 and G5 within ten years", "",
          "| Arm | " + " | ".join(f"seed {s}" for s in range(12)) + " |", "|---|" + "---|" * 12]
    for a in ARMS:
        T = {r["seed"]: r for r in ten if r["arm"] == a}

        def gg(r):
            if r is None:
                return "-"
            g4, g5 = _d(r, "G4"), _d(r, "G5")
            if g4 is None:
                last = [g for g in GATES if _d(r, g) is not None]
                return f"stops at {last[-1] if last else 'D0'}"
            return f"G4 {g4:,.0f}" + (f", G5 {g5:,.0f}" if g5 is not None else "")
        L.append(f"| {ALAB[a]} | " + " | ".join(gg(T.get(s)) for s in range(12)) + " |")
    L += ["", "A cell is the gate day; \"stops at\" names the last gate a campaign reaches in ten years."]
    f5 = _load("e2_five_years_runner.jsonl")
    if f5:
        T10 = _by(ten)
        res = []
        for r in f5:
            t = T10.get((r["part"], r["arm"], r["seed"]))
            if t is None:
                continue
            sn = _snap(t)
            d = [k for k in r if k not in SKIP and json.loads(json.dumps(r[k])) != sn.get(k)]
            res.append(f"{ALAB[r['arm']]} seed {r['seed']}: {'identical' if not d else 'differs'}")
        L += ["", "**Where day 1,826 here differs from the grid, it is the machine:** five-year runs on this runner "
              "([`runs/e2_five_years_runner.jsonl`](runs/e2_five_years_runner.jsonl)) of four campaigns whose "
              "day-1,826 report differs from the grid's give that report exactly (" + "; ".join(res) + ")."]
    for a in ARMS:
        gr = [r for r in grid if r["arm"] == a]
        tr = [r for r in ten if r["arm"] == a]
        sn = [_snap(r) for r in tr]
        G, S, T = _by(gr), _by(sn), _by(tr)
        L += ["", f"### {ALAB[a]}", "",
              gate_table([("the grid, 5 years (AVX-512 runner)", gr), (f"day 1,826 of the 10-year run ({len(tr)} "
                                                                       "seeds)", sn), ("10 years", tr)]), "",
              "| Gate | 10 years against day 1,826 (time alone) | day 1,826 against the grid (the machine) | 10 years "
              "against the grid |", "|---|---|---|---|"]
        for g in GATES:
            L.append(f"| {g} | {_pc(*paired(T, S, g))} | {_pc(*paired(S, G, g))} | {_pc(*paired(T, G, g))} |")
        L += ["", fail_table([("the grid, 5 years", gr), ("day 1,826 here", sn), ("10 years", tr)])]
    return "\n".join(L)


def main():
    from twin.parts6 import bench
    head = ["# Labeled variants beside the grid (issue 588)", "",
            "**Every number here is simulated.** Two variants asked for by the DAL issue 569 synthesis "
            "([DAL PR 645](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/645), "
            "`market/cross-field/synthesis/`: README, \"What it would take\"), beside the 288-campaign grid in "
            "[`runs/runs.jsonl`](runs/runs.jsonl) and not replacing it, and the check that the new labels move "
            "nothing (C2, C8). Seeds 0-11, paired with the grid's. Every requirement is the grid's, and so are "
            "thread 3's matrix (`2b3bc42`) and thread 1's values.", "",
            "**The grid ran on an AVX-512 runner and these on one without** (an AMD EPYC 7763, "
            "[`runs/env_variants.json`](runs/env_variants.json)). Here the grid's code gives the conventional lab's "
            "and the standard GP's campaigns field for field, and BOFN's in all but two of E2's twelve. pKGFN's "
            "differ: its Monte Carlo uses numpy kernels that numpy picks by CPU, and a last-bit difference can move "
            "a near-tie in a ranking (twin/repro.py). So I1's variant is set against a control run on this runner, "
            "E2's ten years against each campaign's own report at day 1,826, and the machine's effect is shown "
            "separately. The findings are in the README's section \"Variants from the issue 569 synthesis\".", "",
            f"Code: `{bench._commit()}` and its runs' tags in the files. Built by `python -m twin.parts6.variants "
            "report`.", ""]
    body = [relabel_section(), "", i1_section(), "", e2_section(), ""]
    (OUT / "variants.md").write_text("\n".join(head + body))
    print("wrote", OUT / "variants.md")


if __name__ == "__main__":
    main()
