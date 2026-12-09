"""pilot.md from pilot.jsonl (out/twin6/checks/r6c/pilot.py): round 6e's pilot, round 6d's grid with the consumables
sized from each lab's own use and the lab learning from cold melts (``cold``). Round 6d's own pilot and its table are
in ``pilot_6d/``, round 6c's in ``pilot_6c/``. Everything is simulated."""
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


def _st(r, k):
    """A run's round 6c stock record for campaign ``k`` (``r6c.stock``: waits by kind and money by kind)."""
    return ((((r or {}).get("r6c") or {}).get("stock") or {}).get(k)) or {}


def _cons(r, k):
    return ((((r or {}).get("r6c") or {}).get("consumables") or {}).get("campaigns") or {}).get(k) or {}


def _at(r, d, k):
    return ((((r or {}).get("readouts") or {}).get("at") or {}).get(d, {}).get("campaigns") or {}).get(k) or {}


def _cold(r, k):
    return ((((r or {}).get("r6c") or {}).get("cold") or {}).get(k)) or {}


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


def same_work(a, b, days=READ) -> bool:
    """Whether two runs did the same work to each readout: best new alloy, new alloys tested, metal's waits, and the
    campaign's money for the work itself (the consumables a run uses, partners and services, the lab's stages). Not
    the stock (``spend['stock']``, metal and the consumables bought on the stock rule): the market draws every order's
    lead, office delay, backorder and fees from one stream (``supply.Market.rng``), so a different consumable order
    moves metal's later draws, and with them its money by a little (neither waits)."""
    if not (a and b):
        return False
    ok = True
    for d in days:
        for k in CAMPS:
            x, y = _at(a, d, k), _at(b, d, k)
            if not (x and y):
                return False
            ok &= x.get("best_new") == y.get("best_new") and x.get("n_new_alloys") == y.get("n_new_alloys")
            ok &= x.get("metal_wait_days") == y.get("metal_wait_days")
            sx, sy = x.get("spend") or {}, y.get("spend") or {}
            ok &= all(abs(sx.get(c, 0.0) - sy.get(c, 0.0)) < 0.02 for c in set(sx) | set(sy) if c != "stock")
    return bool(ok)


def main():
    recs = [json.loads(l) for l in (HERE / "pilot.jsonl").read_text().splitlines() if l.strip()]
    by = {(r["lab"], r["seed"], r["label"]): r for r in recs}
    labs = [l for l in ("vertical", "conventional") if any(k[0] == l for k in by)]
    seeds = sorted({k[1] for k in by})
    trees = sorted({r["code"]["twin_tree"][:7] for r in recs if r.get("code", {}).get("twin_tree")})
    summ = dict(labs={})
    L = ["# Round 6e's pilot: the consumables sized from each lab's own use, and learning from cold melts", "",
         "Made by `python out/twin6/checks/r6c/pilot.py table` from `pilot.jsonl` (`pilot.py run`), on twin tree "
         f"{', '.join(f'`{t}`' for t in trees)}. Two seeds of the heuristic (aluminum) and the funnel (copper), both "
         "labs, HPC scale 1. `main` is the grid as it now runs: every switch on (`used`, `hetero`, `stock`, `consum`, "
         "`cold`), the consumables (argon, the plates, the crucibles, the hBN nozzles, the BN spray) sized from the "
         "lab's own use, generous stock, five years, read at 2, 3 and 5 years. `cap` is the same with round 6d's "
         "sizing (`cons_rule=cap`), on the same draws. The two-year runs are against `main`'s two-year readout. "
         "Round 6d's pilot is in [`pilot_6d/`](pilot_6d/pilot.md), round 6c's in [`pilot_6c/`](pilot_6c/pilot.md). "
         "Everything is simulated.", ""]
    # 1. waits
    L += ["## 1. What waited", "",
          "Charge-days waited (each charge or screen's wait, summed; several can wait at once) for metal and for a "
          "consumable, to each readout, with each sizing; and the consumables' waits with round 5's reorder rule for "
          "them instead (`no-consum`, tier 2's `nocons`, two years, the same draws).", "",
          "| Lab | Seed | Campaign | Metal at 2 / 3 / 5 y | Consumables, own use, at 2 / 3 / 5 y | "
          "Consumables, round 6d's sizing, at 2 / 3 / 5 y | `no-consum`: consumables at 2 y (items short) |",
          "|---|---|---|---|---|---|---|"]
    waits = []
    for lab in labs:
        for s in seeds:
            m, cp, nc = (by.get((lab, s, x)) for x in ("main", "cap", "no-consum"))
            for k in CAMPS:
                mw = [_at(m, d, k).get("metal_wait_days") for d in READ]
                cw = [_at(m, d, k).get("cons_wait_days") for d in READ]
                pw = [_at(cp, d, k).get("cons_wait_days") for d in READ]
                waits += [w for w in mw + cw + pw if w is not None]
                n = _st(nc, k)
                L.append(f"| {LN[lab]} | {s} | {CN[k]} | {' / '.join(_f(w, 1) for w in mw)} | "
                         f"{' / '.join(_f(w, 1) for w in cw)} | {' / '.join(_f(w, 1) for w in pw)} | "
                         f"{_f(n.get('cons_wait_days'), 0)} ({', '.join(n.get('cons_items_short') or []) or '-'}) |")
    # 2. what each lab holds
    op = openings()
    L += ["", "## 2. What each lab holds", "",
          "Each consumable's rule at t = 0 (the planning rate a day, the lead's 99th percentile drawn whole, the "
          "reorder point and the order-up-to level), the opening stock (everything ordered at t = 0 and on the shelf "
          "then; for the crucibles, the pool in rotation included), the stock's value on the shelf at 2, 3 and 5 "
          "years, and the lowest stock at any week's end in five years, with the lab's own use (round 6e) and round "
          "6d's sizing on the same draws. Seed 0 (seed 1's rules are the same; its stock is in the rows).", "",
          "| Lab | Campaign | Item | Sizing | Rate a day / lead99, d / reorder point / order-up-to | Opening stock "
          "(units, $) | On the shelf at 2 / 3 / 5 y | Lowest week (units) | Used in 5 y |",
          "|---|---|---|---|---|---|---|---|---|"]
    for lab in labs:
        for k in CAMPS:
            for it in CONSUM:
                for lbl, nm in (("main", "own use"), ("cap", "round 6d")):
                    m = by.get((lab, 0, lbl))
                    x = (_cons(m, k).get("items") or {}).get(it)
                    if not x or x.get("rule") != "generous":
                        continue
                    o = ((op.get((lab, 0, lbl)) or {}).get(k) or {}).get(it)
                    rule = (f"{x['rate_d']:.3g} / {x['lead99_d']:.0f} / {x['reorder_point']:,.0f} / "
                            f"{x['order_up_to']:,.0f}")
                    sh = " / ".join(_usd(((_at(m, d, k).get("consumables") or {}).get(it) or {}).get("left_usd"))
                                    for d in READ)
                    L.append(f"| {LN[lab]} | {CN[k]} | {IN[it]} | {nm} | {rule} | "
                             f"{_f(o[0], 0) if o else '-'} ({_usd(o[1]) if o else '-'}) | {sh} | "
                             f"{_f(x.get('min_on_hand'), 1)} | {_f(x['used'], 1)} |")
    L += ["", "The consumables' value on the shelf, all items, each campaign (seeds 0 and 1):", "",
          "| Lab | Seed | Campaign | Opening stock: own use / round 6d's | On the shelf at 2 y | At 3 y | At 5 y |",
          "|---|---|---|---|---|---|---|"]
    for lab in labs:
        for s in seeds:
            for k in CAMPS:
                a = sum(v[1] for v in ((op.get((lab, s, "main")) or {}).get(k) or {}).values())
                b = sum(v[1] for v in ((op.get((lab, s, "cap")) or {}).get(k) or {}).values())
                cells = []
                for d in READ:
                    x, y = _at(by.get((lab, s, "main")), d, k), _at(by.get((lab, s, "cap")), d, k)
                    cells.append(f"{_usd(x.get('cons_left_usd'))} / {_usd(y.get('cons_left_usd'))}")
                L.append(f"| {LN[lab]} | {s} | {CN[k]} | {_usd(a)} / {_usd(b)} | " + " | ".join(cells) + " |")
                summ["labs"].setdefault(lab, {}).setdefault(str(s), {})[k] = dict(
                    opening_usd=dict(use=round(a, 2), cap=round(b, 2)),
                    left_usd={d: dict(use=_at(by.get((lab, s, "main")), d, k).get("cons_left_usd"),
                                      cap=_at(by.get((lab, s, "cap")), d, k).get("cons_left_usd")) for d in READ},
                    bought_usd={d: dict(use=_at(by.get((lab, s, "main")), d, k).get("cons_usd"),
                                        cap=_at(by.get((lab, s, "cap")), d, k).get("cons_usd")) for d in READ})
    # 3. spend
    L += ["", "## 3. What the change does to spend", "",
          "The consumables bought by each readout (the opening stock included) with each sizing, and the change; and "
          "the campaign's own money in all (stock, consumables, partners and services, the lab's stages: the row's "
          "`spend`), with each sizing. Same work: whether the two runs did the same work to each readout (best new "
          "alloy, new alloys tested, metal's waits, and the money for the work itself: the consumables a run uses, "
          "partners and services, the lab's stages). Metal's money is beside it: the market draws every order's "
          "lead, office delay, backorder and fees from one stream, so the consumables' different orders move metal's "
          "later draws, and its money by a little; no metal waited with either sizing (section 1). The lab's shared "
          "money (equipment, staff, buildings) doesn't depend on the sizing.", "",
          "| Lab | Seed | Campaign | Consumables bought at 2 y: own use / round 6d's (change) | At 3 y | At 5 y | "
          "Campaign's money at 5 y: own use / round 6d's | Metal bought at 5 y: own use / round 6d's | Same work |",
          "|---|---|---|---|---|---|---|---|---|"]
    chg = {}
    for lab in labs:
        for s in seeds:
            m, cp = by.get((lab, s, "main")), by.get((lab, s, "cap"))
            sw = same_work(m, cp)
            for k in CAMPS:
                cells = []
                for d in READ:
                    x, y = _at(m, d, k).get("cons_usd"), _at(cp, d, k).get("cons_usd")
                    if x is not None and y is not None:
                        chg.setdefault((lab, k, d), []).append(x - y)
                    cells.append(f"{_usd(x)} / {_usd(y)} ({_usd(None if x is None or y is None else x - y)})")
                t5 = sum((_at(m, "1826", k).get("spend") or {}).values()) if _at(m, "1826", k) else None
                c5 = sum((_at(cp, "1826", k).get("spend") or {}).values()) if _at(cp, "1826", k) else None
                m5, mc5 = _at(m, "1826", k).get("metal_usd"), _at(cp, "1826", k).get("metal_usd")
                L.append(f"| {LN[lab]} | {s} | {CN[k]} | " + " | ".join(cells) + f" | {_usd(t5)} / {_usd(c5)} | "
                         f"{_usd(m5)} / {_usd(mc5)} | {'yes' if sw else 'no'} |")
            summ["labs"].setdefault(lab, {}).setdefault(str(s), {})["same_work_main_cap"] = sw
    # 4. prefix identity
    L += ["", "## 4. A two-year run is the five-year run's first two years", "",
          "`on2y` (two years) against `main`'s two-year readout: best new alloy, new alloys tested, the money by "
          "campaign and category, each consumable's use, money bought, stock, its value and its waits, metal's and "
          "the consumables' money, and (round 6e) the freezes read before day 730 (a two-year run also reads freezes "
          "after day 730, in atomizer runs it booked before then, and its own total counts them). They should be "
          "equal.", "",
          "| Lab | Seed | Results and money | Consumables, stock money, freezes |", "|---|---|---|---|"]
    prefix = []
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
                cr = _cold(o2, k)                   # the freezes read before day 730: a two-year run also reads
                fz = cr.get("freezes") or []        # some after it, in runs it booked before, which its own total
                n2 = sum(1 for f in fz if f[0] < 730) if len(fz) == cr.get("reads") else cr.get("reads")   # counts
                okc.append(c.get("cold_reads") == n2)
            ok.append(all(abs((at.get("lab") or {}).get(cat, 0.0) - v) < 0.02 for cat, v in o2["spend"]["lab"].items()))
            prefix.append(all(ok) and bool(okc) and all(okc))
            L.append(f"| {LN[lab]} | {s} | {'yes' if all(ok) else 'NO: ' + str(ok)} | "
                     f"{'yes (' + str(len(okc)) + ' checks)' if okc and all(okc) else 'NO: ' + str(okc)} |")
    # 5. cold melts
    L += ["", "## 5. Learning from cold melts (`cold`), two years", "",
          "`on2y` (`cold` on) against `no-cold` (off, the same draws): the freezes the lab read, the melts it raised "
          "(pours set hotter than the believed liquidus plus the design's superheat), those the furnace's 1,300 degC "
          "capped, the lots poured hotter after a freeze and those stopped after a second freeze; and each campaign's "
          "best new alloy and new alloys tested with `cold` on and off.", "",
          "| Lab | Seed | Campaign | Freezes read | Melts raised | Capped | Hotter redos / stops | First freezes (day, "
          "degC) | Best new: on / off | Tested: on / off |", "|---|---|---|---|---|---|---|---|---|---|"]
    for lab in labs:
        for s in seeds:
            o2, nc = by.get((lab, s, "on2y")), by.get((lab, s, "no-cold"))
            for k in CAMPS:
                c = _cold(o2, k)
                fz = ", ".join(f"{d:.0f}: {T:,.0f}" for d, _, T in (c.get("freezes") or [])[:4]) or "-"
                a, b = (o2 or {}).get("campaigns", {}).get(k) or {}, (nc or {}).get("campaigns", {}).get(k) or {}
                L.append(f"| {LN[lab]} | {s} | {CN[k]} | {c.get('reads', '-')} | {c.get('melts_raised', '-')} | "
                         f"{c.get('capped', '-')} | {c.get('redos', '-')} / {c.get('stops', '-')} | {fz} | "
                         f"{_f(a.get('best_new'), 3)} / {_f(b.get('best_new'), 3)} | "
                         f"{a.get('n_new_alloys', '-')} / {b.get('n_new_alloys', '-')} |")
    L += ["", "And over five years (`main`): freezes read and melts raised to each readout.", "",
          "| Lab | Seed | Campaign | Freezes read by 2 / 3 / 5 y | Melts raised in 5 y | Capped | Hotter redos / stops |",
          "|---|---|---|---|---|---|---|"]
    for lab in labs:
        for s in seeds:
            m = by.get((lab, s, "main"))
            for k in CAMPS:
                c = _cold(m, k)
                fr = " / ".join(_f(_at(m, d, k).get("cold_reads"), 0) for d in READ)
                L.append(f"| {LN[lab]} | {s} | {CN[k]} | {fr} | {c.get('melts_raised', '-')} | {c.get('capped', '-')} | "
                         f"{c.get('redos', '-')} / {c.get('stops', '-')} |")
    # 6. nocons
    L += ["", "## 6. The consumables allowed to run out (`no-consum`, tier 2's `nocons`), two years", "",
          "`no-consum` against `on2y` (the same draws): what waited for a consumable, what was bought and left on the "
          "shelf, and the results.", "",
          "| Lab | Seed | Campaign | Charge-days waited (items short) | Consumables bought / left: `no-consum` | "
          "`on2y` | Best new: `no-consum` / `on2y` | Tested |", "|---|---|---|---|---|---|---|---|"]
    for lab in labs:
        for s in seeds:
            o2, nc = by.get((lab, s, "on2y")), by.get((lab, s, "no-consum"))
            for k in CAMPS:
                g, n = _st(o2, k), _st(nc, k)
                a, b = (nc or {}).get("campaigns", {}).get(k) or {}, (o2 or {}).get("campaigns", {}).get(k) or {}
                L.append(f"| {LN[lab]} | {s} | {CN[k]} | {_f(n.get('cons_wait_days'), 0)} "
                         f"({', '.join(n.get('cons_items_short') or []) or '-'}) | {_usd(n.get('cons_usd'))} / "
                         f"{_usd(n.get('cons_left_usd'))} | {_usd(g.get('cons_usd'))} / {_usd(g.get('cons_left_usd'))} | "
                         f"{_f(a.get('best_new'), 3)} / {_f(b.get('best_new'), 3)} | "
                         f"{a.get('n_new_alloys', '-')} / {b.get('n_new_alloys', '-')} |")
    # 7. readouts
    L += ["", "## 7. The five-year runs, read at 2, 3 and 5 years", "",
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
    # 8. CPU
    rd = HERE.parent / "r6e"
    idt = {lab: json.loads((rd / f"identity_{lab}.json").read_text()) for lab in labs
           if (rd / f"identity_{lab}.json").exists()}
    L += ["", "## 8. CPU", "",
          "The pilot's own CPU seconds on an EPYC 7763 runner (4 vCPU, two runs at a time), about 2.1 times a 9V45's "
          "for the same code (`../batch.md`). Round 6d's two-year run of seed 0 on the same runner is "
          "`../r6e/identity_<lab>.json`'s (round 6d's engine; also two at a time).", ""]
    fac = {}
    for lab in labs:
        def med(lbl):
            v = [by[(lab, s, lbl)]["cpu_seconds"] for s in seeds if (lab, s, lbl) in by]
            return st.median(v) if v else None
        on, nc, ncs, m5, cp5 = med("on2y"), med("no-cold"), med("no-consum"), med("main"), med("cap")
        o0 = (by.get((lab, 0, "on2y")) or {}).get("cpu_seconds")
        r6d = ((idt.get(lab) or {}).get("a") or {}).get("cpu_seconds")
        fac[lab] = dict(cold_over_none=on / nc if on and nc else None, five_over_two=m5 / on if m5 and on else None,
                        r6e_over_r6d_seed0=o0 / r6d if o0 and r6d else None,
                        cap_over_use_5y=cp5 / m5 if cp5 and m5 else None)
        L.append(f"* {LN[lab]}: two years {_f(on, 0)} CPU s (median of the seeds), without `cold` {_f(nc, 0)} "
                 f"({_f(fac[lab]['cold_over_none'], 2)} with it), with the consumables allowed to run out {_f(ncs, 0)}; "
                 f"five years {_f(m5, 0)} ({_f(fac[lab]['five_over_two'], 2)} times two years), with round 6d's sizing "
                 f"{_f(cp5, 0)}; seed 0's two years against round 6d's engine on the same runner: "
                 f"{_f(fac[lab]['r6e_over_r6d_seed0'], 2)}")
    # in one line
    L += ["", "## In one line", "",
          f"* Waits: {'none' if not any(waits) else 'SOME (see section 1)'}: no metal or consumable waited in either "
          "lab at 2, 3 or 5 years with either sizing" if not any(waits) else
          "* Waits: some consumable or metal waited (section 1)",
          f"* Prefix identity: {sum(prefix)} of {len(prefix)} lab-seed pairs equal"]
    for lab in labs:
        for k in CAMPS:
            for d in READ:
                v = chg.get((lab, k, d))
                if v and d == "1826":
                    L.append(f"* {LN[lab]} {CN[k]}: sizing the consumables from the lab's own use changes what they "
                             f"cost by {_usd(st.median(v))} by five years (median of the seeds; "
                             + ", ".join(f"{_usd(st.median(chg[(lab, k, dd)]))} by {int(dd) // 365} y"
                                         for dd in READ[:2] if chg.get((lab, k, dd))) + ")")
    (HERE / "pilot.md").write_text("\n".join(L) + "\n")
    summ.update(waits_any=bool(any(waits)), prefix_equal=prefix, cpu=fac,
                change_usd={f"{lab}/{k}/{d}": v for (lab, k, d), v in chg.items()},
                timed="the pilot's own, two runs at a time on an EPYC 7763")
    (HERE / "pilot_summary.json").write_text(json.dumps(summ, indent=1) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
