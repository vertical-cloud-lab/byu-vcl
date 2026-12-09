"""pilot.md from pilot.jsonl (out/twin6/checks/r6c/pilot.py): round 6d's pilot, round 6c's grid with the consumables
never run out (``consum``). Round 6c's own pilot and its table are in ``pilot_6c/``. Everything is simulated."""
from __future__ import annotations

import json
import lzma
import statistics as st
from pathlib import Path

HERE = Path(__file__).resolve().parent
CAMPS = ("flaime_al", "onr_cu")
CN = {"flaime_al": "Al", "onr_cu": "Cu"}
LN = {"vertical": "automated", "conventional": "conventional"}
CONSUM = ("argon", "bn_nozzle", "bn_spray", "cc_plate", "crucible_coated")
IN = {"argon": "argon (cylinders)", "bn_nozzle": "hBN nozzles", "bn_spray": "BN spray (cans)",
      "cc_plate": "plates", "crucible_coated": "crucibles"}
READ = ("730", "1096", "1826")
TRACK = ("used", "bought_usd", "on_hand", "left_usd", "wait_days")


def _f(x, nd=3):
    return "-" if x is None else (f"{x:,.{nd}f}" if isinstance(x, float) else str(x))


def _usd(x):
    return "-" if x is None else f"${x / 1e3:,.0f}k"


def _st(r, k, src="r6c"):
    """A run's stock record for campaign ``k``: round 6c's (``r6c.stock``: waits by kind and money by kind) or round
    5's (``stock``)."""
    if r is None:
        return {}
    if src == "r6c":
        return (((r.get("r6c") or {}).get("stock") or {}).get(k)) or {}
    return ((r.get("stock") or {}).get(k)) or {}


def _cons(r, k):
    return ((((r or {}).get("r6c") or {}).get("consumables") or {}).get("campaigns") or {}).get(k) or {}


def _at(r, d, k):
    return ((((r or {}).get("readouts") or {}).get("at") or {}).get(d, {}).get("campaigns") or {}).get(k) or {}


def openings() -> dict:
    """(lab, seed, label) -> campaign -> item -> (units, dollars) ordered at t = 0, from the rows: the opening stock,
    the crucible pool's own order included (with ``consum`` on, the pool is on the shelf at t = 0 too)."""
    out = {}
    p = HERE / "pilot_rows.jsonl.xz"
    if not p.exists():
        return out
    with lzma.open(p, "rt") as fh:
        for line in fh:
            r = json.loads(line)
            cfg = r.get("cfg") or {}
            camps = ((((r.get("r6") or {}).get("r6c") or {}).get("consumables") or {}).get("campaigns")) or {}
            d = {}
            for k, c in camps.items():
                for it, x in (c.get("items") or {}).items():
                    o = [q for q in (x.get("orders") or []) if q[0] == 0.0]
                    d.setdefault(k, {})[it] = (sum(q[1] for q in o), sum(q[2] for q in o))
            out[(cfg.get("lab"), cfg.get("seed"), r.get("label"))] = d
    return out


def same_run(a, b) -> bool:
    """Two two-year runs that did the same: best new alloy, new alloys tested, every campaign's and the lab's money by
    category, the stock's money and waits."""
    if not (a and b):
        return False
    ok = a["spend"] == b["spend"]
    for k in CAMPS:
        ca, cb = a["campaigns"][k], b["campaigns"][k]
        ok &= ca["best_new"] == cb["best_new"] and ca["n_new_alloys"] == cb["n_new_alloys"] and ca["spent"] == cb["spent"]
        sa, sb = _st(a, k), _st(b, k)
        ok &= all(sa.get(x) == sb.get(x) for x in ("metal_wait_days", "cons_wait_days", "metal_usd", "cons_usd",
                                                     "metal_left_usd", "cons_left_usd"))
    return bool(ok)


def main():
    recs = [json.loads(l) for l in (HERE / "pilot.jsonl").read_text().splitlines() if l.strip()]
    by = {(r["lab"], r["seed"], r["label"]): r for r in recs}
    labs = [l for l in ("vertical", "conventional") if any(k[0] == l for k in by)]
    seeds = sorted({k[1] for k in by})
    trees = sorted({r["code"]["twin_tree"][:7] for r in recs if r.get("code", {}).get("twin_tree")})
    L = ["# Round 6d's pilot: round 6c with the consumables never run out", "",
         "Made by `python out/twin6/checks/r6c/pilot.py table` from `pilot.jsonl` (`pilot.py run`), on twin tree "
         f"{', '.join(f'`{t}`' for t in trees)}. Two seeds of the heuristic (aluminium) and the funnel (copper), both "
         "labs, HPC scale 1. `main` is the grid as it now runs: every round 6c switch on, round 6d's `consum` "
         "included (argon, the plates, the crucibles, the hBN nozzles and the BN spray stocked as metal is), generous "
         "stock, five years, read at 2, 3 and 5 years. The two-year runs are against its two-year readout. Round "
         "6c's own pilot (before `consum`) is in [`pilot_6c/`](pilot_6c/pilot.md). Everything is simulated.", ""]
    # 1. waits
    L += ["## 1. What waited: metal and the consumables", "",
          "Charge-days waited (each charge or screen's wait, summed; several can wait at once) for a metal item and "
          "for a consumable, to each readout of `main`; the items short in five years; and the consumables' waits "
          "with round 5's reorder rule for them instead (`no-consum`, two years, the same draws).", "",
          "| Lab | Seed | Campaign | Metal: charge-days at 2 / 3 / 5 y | Consumables: charge-days at 2 / 3 / 5 y | "
          "Items short in 5 y | `no-consum`: consumables' charge-days at 2 y (items short) |",
          "|---|---|---|---|---|---|---|"]
    for lab in labs:
        for s in seeds:
            m, nc = by.get((lab, s, "main")), by.get((lab, s, "no-consum"))
            for k in CAMPS:
                mw = " / ".join(_f(_at(m, d, k).get("metal_wait_days"), 1) for d in READ)
                cw = " / ".join(_f(_at(m, d, k).get("cons_wait_days"), 1) for d in READ)
                s5 = _st(m, k)
                short = sorted(set(s5.get("metal_items_short") or []) | set(s5.get("cons_items_short") or [])
                               | set(s5.get("other_items_short") or []))
                n = _st(nc, k)
                L.append(f"| {LN[lab]} | {s} | {CN[k]} | {mw} | {cw} | {', '.join(short) or 'none'} | "
                         f"{_f(n.get('cons_wait_days'), 0)} ({', '.join(n.get('cons_items_short') or []) or '-'}) |")
    # 2. money
    L += ["", "## 2. What the stock costs: metal and the consumables", "",
          "Bought by two years and on the shelf at two years, never waiting (`on2y`, the five-year run's first two "
          "years) against round 5's reorder rule with the same draws (`no-stock` for metal, `no-consum` for the "
          "consumables, each with the other kind still never waiting); and bought by five years and on the shelf at "
          "five (`main`). 'Extra' is the difference in what was bought by two years.", "",
          "| Lab | Seed | Campaign | Metal: bought / left at 2 y | Reorder rule: bought / left | Extra | "
          "Consumables: bought / left at 2 y | Reorder rule: bought / left | Extra | 5 y: metal bought / left | "
          "5 y: consumables bought / left |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    extra = []
    for lab in labs:
        for s in seeds:
            o2, ns, nc, m = (by.get((lab, s, x)) for x in ("on2y", "no-stock", "no-consum", "main"))
            for k in CAMPS:
                g, n, c, g5 = _st(o2, k), _st(ns, k), _st(nc, k), _st(m, k)
                exm = (g["metal_usd"] - n["metal_usd"]) if ("metal_usd" in g and "metal_usd" in n) else None
                exc = (g["cons_usd"] - c["cons_usd"]) if ("cons_usd" in g and "cons_usd" in c) else None
                extra.append((lab, k, exm, exc, (g.get("metal_left_usd", 0) - n.get("metal_left_usd", 0)),
                               (g.get("cons_left_usd", 0) - c.get("cons_left_usd", 0)), g5))
                L.append(f"| {LN[lab]} | {s} | {CN[k]} | {_usd(g.get('metal_usd'))} / {_usd(g.get('metal_left_usd'))} | "
                         f"{_usd(n.get('metal_usd'))} / {_usd(n.get('metal_left_usd'))} | {_usd(exm)} | "
                         f"{_usd(g.get('cons_usd'))} / {_usd(g.get('cons_left_usd'))} | "
                         f"{_usd(c.get('cons_usd'))} / {_usd(c.get('cons_left_usd'))} | {_usd(exc)} | "
                         f"{_usd(g5.get('metal_usd'))} / {_usd(g5.get('metal_left_usd'))} | "
                         f"{_usd(g5.get('cons_usd'))} / {_usd(g5.get('cons_left_usd'))} |")
    # 3. each consumable
    L += ["", "## 3. Each consumable over five years (`main`)", "",
          "The rule (the planning rate a day, the lead's 99th percentile drawn whole and the reorder point, at "
          "t = 0), the opening stock (everything ordered at t = 0 and on the shelf then; for the crucibles, the pool in "
          "rotation included), what five years used, the orders (the opening ones included) and their money, what is "
          "on the shelf at "
          "the end, and the lowest stock at any week's end. Every row also carries the stock at each week's end and "
          "every order (`pilot_rows.jsonl.xz`, `r6.r6c.consumables`).", "",
          "| Lab | Seed | Campaign | Item | Rate a day / lead99, d / reorder point | Opening stock (units, $) | "
          "Used in 5 y | Orders | Bought in 5 y (opening stock included) | On the shelf at 5 y (units, $) | Lowest week |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    op = openings()
    for lab in labs:
        for s in seeds:
            m = by.get((lab, s, "main"))
            for k in CAMPS:
                items = _cons(m, k).get("items") or {}
                for it in CONSUM:
                    x = items.get(it)
                    if not x or (x.get("rule") != "generous" and not x.get("used")):
                        continue
                    o = ((op.get((lab, s, "main")) or {}).get(k) or {}).get(it)
                    rule = (f"{x['rate_d']:.3g} / {x['lead99_d']:.0f} / {x['reorder_point']:,.0f}"
                            if x.get("rule") == "generous" and x.get("rate_d") else "reorder rule")
                    L.append(f"| {LN[lab]} | {s} | {CN[k]} | {IN[it]} | {rule} | "
                             f"{_f(o[0], 0) if o else '-'} ({_usd(o[1]) if o else '-'}) | {_f(x['used'], 1)} | "
                             f"{x['n_orders']} | {_usd(x['bought_usd'])} | {_f(x['on_hand'], 0)} ({_usd(x['left_usd'])}) | "
                             f"{_f(x.get('min_on_hand'), 1)} |")
    # 4. readouts
    L += ["", "## 4. The five-year runs, read at 2, 3 and 5 years", "",
          "Best new alloy (utility) and new alloys tested by each readout; the decade question's first day within 5, "
          "2 and 1 % of the oracle's best (none: not within five years); the lab's money at five years.", "",
          "| Lab | Seed | Campaign | Best new at 2 / 3 / 5 y | New alloys at 2 / 3 / 5 y | Day within 5 / 2 / 1 % | "
          "Lab's money at 5 y |", "|---|---|---|---|---|---|---|"]
    for lab in labs:
        for s in seeds:
            m = by.get((lab, s, "main"))
            if not m:
                continue
            ro = m.get("readouts") or {}
            for k in CAMPS:
                bn = " / ".join(_f(_at(m, d, k).get("best_new"), 3) for d in READ)
                nn = " / ".join(_f(_at(m, d, k).get("n_new_alloys"), 0) for d in READ)
                w = (ro.get("within") or {}).get(k) or {}
                wd = " / ".join(_f(w.get(p), 0) for p in ("0.05", "0.02", "0.01"))
                lab5 = (ro.get("at") or {}).get("1826", {}).get("lab") or {}
                L.append(f"| {LN[lab]} | {s} | {CN[k]} | {bn} | {nn} | {wd} | "
                         f"{_usd(sum(lab5.values())) if lab5 else '-'} |")
    # 5. prefix identity
    L += ["", "## 5. A two-year run is the five-year run's first two years", "",
          "`on2y` (two years) against `main`'s two-year readout: best new alloy, new alloys tested, the money by "
          "campaign and category, and (round 6d) each consumable's use, money bought, stock, its value and its "
          "waits, and metal's and the consumables' money. They should be equal.", "",
          "| Lab | Seed | Results and money | Consumables and stock money |", "|---|---|---|---|"]
    for lab in labs:
        for s in seeds:
            o2, m = by.get((lab, s, "on2y")), by.get((lab, s, "main"))
            if not (o2 and m):
                continue
            at = (m.get("readouts") or {}).get("at", {}).get("730") or {}
            ok, okc = [], []
            for k in CAMPS:
                c = at.get("campaigns", {}).get(k) or {}
                ok.append(abs(c.get("best_new", -1) - o2["campaigns"][k]["best_new"]) < 6e-5)
                ok.append(c.get("n_new_alloys") == o2["campaigns"][k]["n_new_alloys"])
                sp = o2["spend"]["campaigns"][k]
                ok.append(all(abs((c.get("spend") or {}).get(cat, 0.0) - v) < 0.02 for cat, v in sp.items()))
                items = _cons(o2, k).get("items") or {}
                for it, x in items.items():
                    y = (c.get("consumables") or {}).get(it)
                    okc.append(y is not None and all(x.get(f) == y.get(f) for f in TRACK))
                g = _st(o2, k)
                okc.append(all(g.get(f) == c.get(f) for f in ("metal_usd", "metal_left_usd", "cons_usd",
                                                              "cons_left_usd", "cons_wait_days", "metal_wait_days")))
            ok.append(all(abs((at.get("lab") or {}).get(cat, 0.0) - v) < 0.02 for cat, v in o2["spend"]["lab"].items()))
            L.append(f"| {LN[lab]} | {s} | {'yes' if all(ok) else 'NO: ' + str(ok)} | "
                     f"{'yes (' + str(len(okc)) + ' checks)' if okc and all(okc) else 'NO: ' + str(okc)} |")
    # 6. each switch alone
    L += ["", "## 6. Each switch off alone, and the plates bought early (two years, the same draws)", "",
          "Best new alloy and new alloys tested at two years, against `on2y`, and whether the run did exactly what "
          "`on2y` did (results, money by category, stock money and waits). `pre60` should: with `consum` on, the "
          "plates' and nozzles' opening stock is on the shelf at t = 0 anyway.", "",
          "| Lab | Seed | Run | Al best / tested | Cu best / tested | Same as `on2y` | CPU s |",
          "|---|---|---|---|---|---|---|"]
    moot = []
    for lab in labs:
        for s in seeds:
            o2 = by.get((lab, s, "on2y"))
            for lbl in ("on2y", "no-used", "no-hetero", "no-stock", "no-consum", "pre60", "r6b"):
                r = by.get((lab, s, lbl))
                if not r:
                    continue
                c = r["campaigns"]
                same = "-" if lbl in ("on2y", "r6b") else ("yes" if same_run(r, o2) else "no")
                if lbl == "pre60":
                    moot.append(same == "yes")
                L.append(f"| {LN[lab]} | {s} | {lbl} | {c['flaime_al']['best_new']:.3f} / "
                         f"{c['flaime_al']['n_new_alloys']} | {c['onr_cu']['best_new']:.3f} / "
                         f"{c['onr_cu']['n_new_alloys']} | {same} | {r['cpu_seconds']:,.0f} |")
    # 7. crucible pools
    L += ["", "## 7. The crucibles in rotation", "",
          "With `consum` on, each family's pool is part of the opening stock, on the shelf at t = 0; with it off it "
          "arrives after its order's lead (BYU's purchase order and a 21-day median). Runs that waited for a crucible "
          "and the hours they waited, two years.", "",
          "| Lab | Seed | Family | `on2y`: pool in on day / runs waited / hours | `no-consum`: pool in on day / runs "
          "waited / hours |", "|---|---|---|---|---|"]
    for lab in labs:
        for s in seeds:
            o2, nc = by.get((lab, s, "on2y")), by.get((lab, s, "no-consum"))
            for k in CAMPS:
                a = ((o2 or {}).get("crucibles") or {}).get(k) or {}
                b = ((nc or {}).get("crucibles") or {}).get(k) or {}
                L.append(f"| {LN[lab]} | {s} | {CN[k]} | {_f(a.get('arrive_d'), 1)} / {a.get('runs_waited', '-')} / "
                         f"{_f(a.get('wait_h_total'), 0)} | {_f(b.get('arrive_d'), 1)} / {b.get('runs_waited', '-')} / "
                         f"{_f(b.get('wait_h_total'), 0)} |")
    # 8. used equipment
    L += ["", "## 8. What the automated lab bought used (round 6c's trade-off)", ""]
    for s in seeds:
        m = by.get(("vertical", s, "main"))
        if not m:
            continue
        u = (m.get("r6c") or {}).get("used") or {}
        L.append(f"* seed {s}: bought used {', '.join(u.get('bought') or []) or 'nothing'}; collected ourselves "
                 f"{', '.join(u.get('collected') or []) or 'none'}; duds {', '.join(u.get('duds') or []) or 'none'}; "
                 f"saved {_usd(u.get('usd_saved'))} in all")
    # 9. noise
    L += ["", "## 9. Heteroscedastic noise", ""]
    for lab in labs:
        for s in seeds:
            m = by.get((lab, s, "main"))
            if not m:
                continue
            h = (m.get("r6c") or {}).get("hetero") or {}
            n = (m.get("noise") or {}).get("counts")
            L.append(f"* {LN[lab]}, seed {s}: readings given the absolute floor {json.dumps(h.get('readings_with_floor'))};"
                     f" round 6b's counts (parts, sessions, runs, gas lots) {json.dumps(n)}")
    # 10. CPU
    L += ["", "## 10. CPU", "",
          "The pilot's own CPU seconds. Some of its runs shared this 4-vCPU runner (two cores, two threads each) with "
          "a third process (round 6d's identity check while the automated lab's five-year runs went, then the "
          "diagnosis in `../r6d/al_fails.md` during seed 1's two-year runs), which puts two runs on one core and "
          "raises their CPU seconds. [`../r6d/retime.md`](../r6d/retime.md) times the two-year runs again with nothing "
          "else running; its factors are the ones `pilot_summary.json` keeps.", ""]
    fac, f5 = {}, {}
    for lab in labs:
        on = [by[(lab, s, "on2y")]["cpu_seconds"] for s in seeds if (lab, s, "on2y") in by]
        b6 = [by[(lab, s, "r6b")]["cpu_seconds"] for s in seeds if (lab, s, "r6b") in by]
        nc = [by[(lab, s, "no-consum")]["cpu_seconds"] for s in seeds if (lab, s, "no-consum") in by]
        m5 = [by[(lab, s, "main")]["cpu_seconds"] for s in seeds if (lab, s, "main") in by]
        if on and b6:
            fac[lab] = st.median(on) / st.median(b6)
        if m5 and on:
            f5[lab] = st.median(m5) / st.median(on)
        L.append(f"* {LN[lab]}: two years with round 6d {_f(st.median(on) if on else None, 0)} CPU s, without `consum` "
                 f"{_f(st.median(nc) if nc else None, 0)}, round 6b {_f(st.median(b6) if b6 else None, 0)} (ratio to "
                 f"round 6b {_f(fac.get(lab), 2)}); five years {_f(st.median(m5) if m5 else None, 0)} "
                 f"({_f(f5.get(lab), 2)} times two years)")
    rt = HERE.parent / "r6d" / "retime.json"
    clean = json.loads(rt.read_text())["factors"] if rt.exists() else {}
    if clean:
        L.append("* timed again alone (`../r6d/retime.md`): round 6d's two-year runs took "
                 + "; ".join(f"{LN[lab]} {clean[lab]['r6d_over_r6b']:.2f} times round 6b's CPU and "
                             f"{clean[lab]['consum_over_none']:.2f} times the same runs without `consum`"
                             for lab in labs if lab in clean))
    # in one line
    L += ["", "## In one line", ""]
    if moot:
        L.append(f"* `pre60` did exactly what `on2y` did in {sum(moot)} of {len(moot)} lab-seed pairs: with the "
                 "consumables' opening stock on the shelf at t = 0, buying plates and nozzles 60 days earlier changes "
                 "nothing.")
    for lab in labs:
        for k in CAMPS:
            v = [e for e in extra if e[0] == lab and e[1] == k]
            em = [e[2] for e in v if e[2] is not None]
            ec = [e[3] for e in v if e[3] is not None]
            lm = [e[4] for e in v]
            lc = [e[5] for e in v]
            c5 = [e[6].get("cons_usd") for e in v if e[6].get("cons_usd") is not None]
            l5 = [e[6].get("cons_left_usd") for e in v if e[6].get("cons_left_usd") is not None]
            if em or ec:
                L.append(f"* {LN[lab]} {CN[k]} (medians of the seeds): never waiting for metal bought "
                         f"{_usd(st.median(em) if em else None)} more by two years than round 5's rule "
                         f"({_usd(st.median(lm))} more of it on the shelf); for the consumables "
                         f"{_usd(st.median(ec) if ec else None)} more ({_usd(st.median(lc))} more on the shelf); "
                         f"consumables bought in five years {_usd(st.median(c5) if c5 else None)}, "
                         f"{_usd(st.median(l5) if l5 else None)} of it still on the shelf at the end")
    af = HERE.parent / "r6d" / "al_fails.md"
    L += ["", "## 11. Seed 1's aluminium in the automated lab", "",
          "With every switch on, seed 1's aluminium tested 186 new alloys in two years (round 6c's same seed: 685; "
          "with `consum` on and any one other switch off: 602-639). From about day 150 most of its atomizer runs "
          "failed as cold melts: the heuristic chose zirconium-bearing alloys and set the melt by the open "
          "database's liquidus, which is below theirs, so its lots seldom reached the 30 g a print takes. "
          + ("[`../r6d/al_fails.md`](../r6d/al_fails.md) runs it down, and whether `consum` makes it likelier."
             if af.exists() else "")]
    (HERE / "pilot.md").write_text("\n".join(L) + "\n")
    (HERE / "pilot_summary.json").write_text(json.dumps(dict(
        time_factor_fast=clean and {lab: clean[lab]["r6d_over_r6b"] for lab in clean} or fac,
        time_factor_fast_pilot=fac, consum_cpu_factor={lab: clean[lab]["consum_over_none"] for lab in clean},
        timed="checks/r6d/retime.json (alone)" if clean else "the pilot's own (some runs shared the runner)",
        five_over_two_years_pilot=f5, pre60_same_as_on2y=moot), indent=1) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
