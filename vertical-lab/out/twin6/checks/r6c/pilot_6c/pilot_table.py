"""pilot.md from pilot.jsonl (out/twin6/checks/r6c/pilot.py). Everything is simulated."""
from __future__ import annotations

import json
import statistics as st
from pathlib import Path

HERE = Path(__file__).resolve().parent
CAMPS = ("flaime_al", "onr_cu")
CN = {"flaime_al": "Al", "onr_cu": "Cu"}
LN = {"vertical": "automated", "conventional": "conventional"}


def _f(x, nd=3):
    return "-" if x is None else (f"{x:,.{nd}f}" if isinstance(x, float) else str(x))


def _usd(x):
    return "-" if x is None else f"${x / 1e3:,.0f}k"


def main():
    recs = [json.loads(l) for l in (HERE / "pilot.jsonl").read_text().splitlines() if l.strip()]
    by = {(r["lab"], r["seed"], r["label"]): r for r in recs}
    labs = [l for l in ("vertical", "conventional") if any(k[0] == l for k in by)]
    seeds = sorted({k[1] for k in by})
    L = ["# Round 6c's pilot", "",
         "Made by `python out/twin6/checks/r6c/pilot.py table` from `pilot.jsonl` (`pilot.py run`). Two seeds of the "
         "heuristic (aluminium) and the funnel (copper), both labs, HPC scale 1. `main` is round 6c as the grid runs it "
         "(every switch on, generous metal stock, five years), read at 2, 3 and 5 years; the two-year runs are against "
         "its two-year readout. Everything is simulated.", ""]
    # 1. metal waits
    L += ["## 1. Metal waited for", "",
          "Charge-days waited (each charge or screen's wait, summed: several can wait at once) for a metal item, to "
          "each readout (`main`); for anything else, to two years (`on2y`, the same run's first two years) and to "
          "five (`main`); and for anything at all in round 6b's two-year run (`r6b`, the reorder rule, its own "
          "draws).", "",
          "| Lab | Seed | Campaign | Metal: charge-days at 2 / 3 / 5 y | Other: charge-days at 2 / 5 y (stockouts at 5 y) | "
          "Items short | r6b: charge-days (stockouts) |",
          "|---|---|---|---|---|---|---|"]
    for lab in labs:
        for s in seeds:
            m, b, o2 = by.get((lab, s, "main")), by.get((lab, s, "r6b")), by.get((lab, s, "on2y"))
            for k in CAMPS:
                at = (m or {}).get("readouts", {}).get("at", {})
                mw = " / ".join(_f((at.get(d, {}).get("campaigns", {}).get(k) or {}).get("metal_wait_days"), 1)
                                for d in ("730", "1096", "1826"))
                st5 = ((m or {}).get("stock") or {}).get(k) or {}
                st2 = ((o2 or {}).get("stock") or {}).get(k) or {}
                bs = ((b or {}).get("stock") or {}).get(k) or {}
                L.append(f"| {LN[lab]} | {s} | {CN[k]} | {mw} | {_f(st2.get('other_wait_days'), 0)} / "
                         f"{_f(st5.get('other_wait_days'), 0)} ({st5.get('n_stockouts', '-')}) | "
                         f"{', '.join(st5.get('other_items_short') or []) or '-'} | {_f(bs.get('days_waited'), 0)} "
                         f"({bs.get('n_stockouts', '-')}) |")
    # 2. stock money
    L += ["", "## 2. What the metal stock costs", "",
          "Stock bought to two and five years and left on the shelf at the end, generous (`main`; `on2y` at two "
          "years) against the reorder rule with the same draws (`no-stock`, two years) and round 6b's reorder rule "
          "(`r6b`, its own draws).", "",
          "| Lab | Seed | Campaign | Generous: bought by 2 y / left at 2 y | Reorder (same draws): bought / left | "
          "Extra bought by 2 y | Generous: bought by 5 y / left at 5 y | r6b: bought / left |",
          "|---|---|---|---|---|---|---|---|"]
    extra = []
    for lab in labs:
        for s in seeds:
            o2, ns, m, b = (by.get((lab, s, x)) for x in ("on2y", "no-stock", "main", "r6b"))
            for k in CAMPS:
                g = ((o2 or {}).get("stock") or {}).get(k) or {}
                n = ((ns or {}).get("stock") or {}).get(k) or {}
                g5 = ((m or {}).get("stock") or {}).get(k) or {}
                bb = ((b or {}).get("stock") or {}).get(k) or {}
                ex = (g.get("stock_usd") - n.get("stock_usd")) if (g.get("stock_usd") is not None
                                                                   and n.get("stock_usd") is not None) else None
                if ex is not None:
                    extra.append((lab, k, ex, g.get("left_usd", 0) - n.get("left_usd", 0)))
                L.append(f"| {LN[lab]} | {s} | {CN[k]} | {_usd(g.get('stock_usd'))} / {_usd(g.get('left_usd'))} | "
                         f"{_usd(n.get('stock_usd'))} / {_usd(n.get('left_usd'))} | {_usd(ex)} | "
                         f"{_usd(g5.get('stock_usd'))} / {_usd(g5.get('left_usd'))} | "
                         f"{_usd(bb.get('stock_usd'))} / {_usd(bb.get('left_usd'))} |")
    # 3. readouts
    L += ["", "## 3. The five-year runs, read at 2, 3 and 5 years", "",
          "Best new alloy (utility) and new alloys tested by each readout; the decade question's first day within 5, "
          "2 and 1 % of the oracle's best (none: not within five years).", "",
          "| Lab | Seed | Campaign | Best new at 2 / 3 / 5 y | New alloys at 2 / 3 / 5 y | Day within 5 / 2 / 1 % | "
          "Lab's money at 5 y |", "|---|---|---|---|---|---|---|"]
    for lab in labs:
        for s in seeds:
            m = by.get((lab, s, "main"))
            if not m:
                continue
            ro = m.get("readouts") or {}
            at = ro.get("at", {})
            for k in CAMPS:
                bn = " / ".join(_f((at.get(d, {}).get("campaigns", {}).get(k) or {}).get("best_new"), 3)
                                for d in ("730", "1096", "1826"))
                nn = " / ".join(_f((at.get(d, {}).get("campaigns", {}).get(k) or {}).get("n_new_alloys"), 0)
                                for d in ("730", "1096", "1826"))
                w = (ro.get("within") or {}).get(k) or {}
                wd = " / ".join(_f(w.get(p), 0) for p in ("0.05", "0.02", "0.01"))
                lab5 = at.get("1826", {}).get("lab") or {}
                L.append(f"| {LN[lab]} | {s} | {CN[k]} | {bn} | {nn} | {wd} | "
                         f"{_usd(sum(lab5.values())) if lab5 else '-'} |")
    # 4. prefix identity
    L += ["", "## 4. A two-year run is the five-year run's first two years", "",
          "`on2y` (two years) against `main`'s two-year readout: best new alloy, new alloys tested, and the money by "
          "campaign and category. Round 6c draws ten years for every run, so they should be equal.", "",
          "| Lab | Seed | Equal |", "|---|---|---|"]
    for lab in labs:
        for s in seeds:
            o2, m = by.get((lab, s, "on2y")), by.get((lab, s, "main"))
            if not (o2 and m):
                continue
            at = (m.get("readouts") or {}).get("at", {}).get("730") or {}
            ok = []
            for k in CAMPS:
                c = at.get("campaigns", {}).get(k) or {}
                ok.append(abs(c.get("best_new", -1) - o2["campaigns"][k]["best_new"]) < 6e-5)
                ok.append(c.get("n_new_alloys") == o2["campaigns"][k]["n_new_alloys"])
                sp = o2["spend"]["campaigns"][k]
                ok.append(all(abs((c.get("spend") or {}).get(cat, 0.0) - v) < 0.02 for cat, v in sp.items()))
            ok.append(all(abs((at.get("lab") or {}).get(cat, 0.0) - v) < 0.02 for cat, v in o2["spend"]["lab"].items()))
            L.append(f"| {LN[lab]} | {s} | {'yes' if all(ok) else 'NO: ' + str(ok)} |")
    # 5. each switch alone
    L += ["", "## 5. Each switch off alone, and the plates bought early (two years, the same draws)", "",
          "Best new alloy and new alloys tested at two years, against `on2y`; CPU seconds.", "",
          "| Lab | Seed | Run | Al best / tested | Cu best / tested | CPU s |", "|---|---|---|---|---|---|"]
    for lab in labs:
        for s in seeds:
            for lbl in ("on2y", "no-used", "no-hetero", "no-stock", "pre60", "r6b"):
                r = by.get((lab, s, lbl))
                if not r:
                    continue
                c = r["campaigns"]
                L.append(f"| {LN[lab]} | {s} | {lbl} | {c['flaime_al']['best_new']:.3f} / "
                         f"{c['flaime_al']['n_new_alloys']} | {c['onr_cu']['best_new']:.3f} / "
                         f"{c['onr_cu']['n_new_alloys']} | {r['cpu_seconds']:,.0f} |")
    # 6. used equipment
    L += ["", "## 6. What the automated lab bought used (round 6c's trade-off)", ""]
    for s in seeds:
        m = by.get(("vertical", s, "main"))
        if not m:
            continue
        u = (m.get("r6c") or {}).get("used") or {}
        L.append(f"* seed {s}: bought used {', '.join(u.get('bought') or []) or 'nothing'}; collected ourselves "
                 f"{', '.join(u.get('collected') or []) or 'none'}; duds {', '.join(u.get('duds') or []) or 'none'}; "
                 f"saved {_usd(u.get('usd_saved'))} in all; days bought "
                 f"{json.dumps(u.get('days_bought') or {})}")
    # 7. noise
    L += ["", "## 7. Heteroscedastic noise", ""]
    for lab in labs:
        for s in seeds:
            m = by.get((lab, s, "main"))
            if not m:
                continue
            h = (m.get("r6c") or {}).get("hetero") or {}
            n = (m.get("noise") or {}).get("counts")
            L.append(f"* {LN[lab]}, seed {s}: readings given the absolute floor {json.dumps(h.get('readings_with_floor'))};"
                     f" round 6b's counts (parts, sessions, runs, gas lots) {json.dumps(n)}")
    # 8. CPU
    L += ["", "## 8. CPU", ""]
    fac = {}
    for lab in labs:
        on = [by[(lab, s, "on2y")]["cpu_seconds"] for s in seeds if (lab, s, "on2y") in by]
        b6 = [by[(lab, s, "r6b")]["cpu_seconds"] for s in seeds if (lab, s, "r6b") in by]
        m5 = [by[(lab, s, "main")]["cpu_seconds"] for s in seeds if (lab, s, "main") in by]
        if on and b6:
            fac[lab] = st.median(on) / st.median(b6)
        L.append(f"* {LN[lab]}: two years with round 6c {_f(st.median(on) if on else None, 0)} CPU s, round 6b "
                 f"{_f(st.median(b6) if b6 else None, 0)} (ratio {_f(fac.get(lab), 2)}); five years "
                 f"{_f(st.median(m5) if m5 else None, 0)} ({_f(st.median(m5) / st.median(on) if (m5 and on) else None, 2)}"
                 f" times two years)")
    if extra:
        L += ["", "## Extra stock, in one line", ""]
        for lab in labs:
            for k in CAMPS:
                v = [e for l, kk, e, _ in extra if l == lab and kk == k]
                lf = [x for l, kk, _, x in extra if l == lab and kk == k]
                if v:
                    L.append(f"* {LN[lab]} {CN[k]}: generous stock bought {_usd(st.median(v))} more by two years than "
                             f"the reorder rule with the same draws (median of the seeds), {_usd(st.median(lf))} more "
                             f"of it still on the shelf")
    (HERE / "pilot.md").write_text("\n".join(L) + "\n")
    (HERE / "pilot_summary.json").write_text(json.dumps(dict(time_factor_fast=fac), indent=1) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
