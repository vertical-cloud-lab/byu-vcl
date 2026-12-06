"""Round 18 (#303, PR #318): the 102 bill lines round 17 left without a price, priced and merged into out/bill.json.

Sterling, 2026-12-01: "Price the 102 bill lines that have no price, with vendor links and the same midpoint-and-range
convention, and update the combined totals in safety/README.md, the bills and safety/handoffs.md."

The prices are in out/pricing_r18.json: one record per line (its low and high, one-time and yearly, for the line's
count), what it is (cash: a purchase, a contractor, a fee or a rental; staff: in-house hours at one loaded rate; mixed:
both, with the staff part given), the basis, the vendor and the page the figure is on. The midpoint is (low + high) / 2,
as for every other line. This merges them into out/bill.json and recomputes every total from the lines (the totals
before this round are kept under "before_r18"), so the arithmetic can be re-run:

    python3 safety/price_r18.py            # out/bill.json updated; prints the totals and what moved
    python3 safety/price_r18.py --check    # recompute only, change nothing

Staff time is priced but kept apart: the headline one-time and yearly figures are cash, as before (handoffs.md's
placeholders said "before staff time"), and "staff" totals sit beside them, so nothing that already counts people's
hours elsewhere (upkeep.py, the twin) counts them twice.
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BILL = HERE / "out" / "bill.json"
PRICES = HERE / "out" / "pricing_r18.json"
# Round 17's README: "The electrical fit-out #481 places but does not price (T1, T2, LP-N, LP-S, PP-4): not a safety
# cost; it belongs with notes/voltage.md's fit-out." So these are priced, but moved out of #318's safety totals into a
# figure of their own (where "fitout"), as the conditional lines and the options are
FITOUT = {"L361", "L362", "L363"}


def _mid(lo, hi):
    if lo is None and hi is None:
        return None
    lo = hi if lo is None else lo
    hi = lo if hi is None else hi
    return round((lo + hi) / 2.0, 2)


def _f(x):
    return None if x is None else float(x)


def merge(bill: dict, prices: dict) -> tuple[dict, list]:
    """Each priced line's figures into its bill line. -> (bill, the ids priced)."""
    lines = {ln["id"]: ln for ln in bill["lines"]}
    priced = []
    for p in prices["lines"]:
        ln = lines[p["id"]]
        olo, ohi = _f(p.get("one_time_lo")), _f(p.get("one_time_hi"))
        ylo, yhi = _f(p.get("yearly_lo")), _f(p.get("yearly_hi"))
        if ln.get("count") is None and p.get("count_used") is not None:
            ln["count"] = p["count_used"]
        ln["one_time_usd"], ln["one_time_lo"], ln["one_time_hi"] = _mid(olo, ohi), olo, ohi
        ln["yearly_usd"], ln["yearly_lo"], ln["yearly_hi"] = _mid(ylo, yhi), ylo, yhi
        if ln["one_time_usd"] is not None and ln["one_time_lo"] is None:
            ln["one_time_lo"] = ln["one_time_hi"] = ln["one_time_usd"]
        if ln["yearly_usd"] is not None and ln["yearly_lo"] is None:
            ln["yearly_lo"] = ln["yearly_hi"] = ln["yearly_usd"]
        cnt = ln.get("count") or 0
        ln["unit_usd"] = round(ln["one_time_usd"] / cnt, 2) if ln["one_time_usd"] and cnt else ln.get("unit_usd")
        kind = p.get("kind", "cash")
        ln["cost_kind"] = kind
        st = {}
        if kind in ("staff", "mixed"):
            for k in ("one_time", "yearly"):
                slo, shi = p.get(f"{k}_staff_lo"), p.get(f"{k}_staff_hi")
                if kind == "staff" and slo is None and shi is None:
                    slo, shi = ln[f"{k}_lo"], ln[f"{k}_hi"]
                if slo is not None or shi is not None:
                    st[k] = dict(lo=_f(slo), hi=_f(shi), mid=_mid(_f(slo), _f(shi)))
        ln["staff_part"] = st or None
        ln["price_basis"] = "round 18: " + (p.get("basis") or "")
        ln["vendor"] = p.get("vendor") or ""
        ln["urls"] = [u for u in (p.get("url"), p.get("url2")) if u]
        ln["priced_r18"] = True
        if p["id"] in FITOUT:
            ln["where"] = "fitout"
            ln["note"] = (ln.get("note") + " " if ln.get("note") else "") + \
                "Round 18: the electrical fit-out, not a safety cost (round 17's ruling): priced, outside the totals."
        if p.get("note"):
            ln["note"] = (ln.get("note") + " " if ln.get("note") else "") + "Round 18: " + p["note"]
        priced.append(p["id"])
    bill["unpriced"] = [u for u in bill["unpriced"] if u["line"] not in set(priced)]
    return bill, priced


def _part(ln, field, kind):
    """A line's one-time or yearly figure (mid, lo, hi) split into cash and staff."""
    mid, lo, hi = ln.get(f"{field}_usd"), ln.get(f"{field}_lo"), ln.get(f"{field}_hi")
    if mid is None:
        return (0.0, 0.0, 0.0)
    lo = mid if lo is None else lo
    hi = mid if hi is None else hi
    st = (ln.get("staff_part") or {}).get(field)
    s = (st["mid"] or 0.0, st["lo"] or 0.0, st["hi"] or 0.0) if st else (0.0, 0.0, 0.0)
    if kind == "staff":
        return s
    return (mid - s[0], lo - s[1], hi - s[2])


def totals(bill: dict) -> dict:
    """Every total from the lines, cash and staff apart."""
    lines = bill["lines"]

    def acc(sel, kind="cash"):
        o = [0.0, 0.0, 0.0]
        y = [0.0, 0.0, 0.0]
        for ln in sel:
            for i, v in enumerate(_part(ln, "one_time", kind)):
                o[i] += v
            for i, v in enumerate(_part(ln, "yearly", kind)):
                y[i] += v
        return dict(one_time_usd=round(o[0], 2), one_time_lo=round(o[1], 2), one_time_hi=round(o[2], 2),
                    yearly_usd=round(y[0], 2), yearly_lo=round(y[1], 2), yearly_hi=round(y[2], 2))

    f318 = [ln for ln in lines if ln["where"] == "318"]
    out = dict(pr318_floor=acc(f318), pr318_floor_staff=acc(f318, "staff"))
    inpr = [ln for ln in f318 if ln["in_pr318_before_batch"]]
    new = [ln for ln in f318 if not ln["in_pr318_before_batch"]]
    a_in, a_new = acc(inpr), acc(new)
    out["pr318_floor"].update(
        one_time_in_pr318=a_in["one_time_usd"],
        one_time_in_pr318_priced_there=acc([ln for ln in inpr if ln["in_pr318_before_batch"] == "priced"])["one_time_usd"],
        one_time_in_pr318_unpriced_there=acc([ln for ln in inpr if ln["in_pr318_before_batch"] == "unpriced"])["one_time_usd"],
        one_time_new=a_new["one_time_usd"], one_time_new_lo=a_new["one_time_lo"], one_time_new_hi=a_new["one_time_hi"],
        # the yearly part already in #318 ($300, #485's liners) is round 17's figure: no priced line changes it
        yearly_in_pr318=bill["totals"]["pr318_floor"].get("yearly_in_pr318", 0.0),
        yearly_new=None)
    out["pr318_floor"]["yearly_new"] = round(out["pr318_floor"]["yearly_usd"] - out["pr318_floor"]["yearly_in_pr318"], 2)
    out["pr318_floor_building_work_part"] = acc([ln for ln in f318 if ln["scope"] == "building"])
    out["pr344_building"] = acc([ln for ln in lines if ln["where"] == "344"])
    out["electrical_fitout_not_safety"] = acc([ln for ln in lines if ln["where"] == "fitout"])
    for k in ("conditional", "options"):
        out[k] = bill["totals"][k]
    by = {}
    for g in dict.fromkeys(ln["group"] for ln in f318):
        sel = [ln for ln in f318 if ln["group"] == g]
        c, s = acc(sel), acc(sel, "staff")
        ci, cn = acc([ln for ln in sel if ln["in_pr318_before_batch"]]), acc([ln for ln in sel
                                                                             if not ln["in_pr318_before_batch"]])
        old = bill["totals"]["by_group"].get(g, {})
        by[g] = dict(c, one_time_in_pr318=ci["one_time_usd"],
                     one_time_in_pr318_unpriced_there=old.get("one_time_in_pr318_unpriced_there", 0.0)
                     + acc([ln for ln in sel if ln["in_pr318_before_batch"] == "unpriced" and ln.get("priced_r18")])
                     ["one_time_usd"],
                     one_time_new=cn["one_time_usd"], one_time_new_lo=cn["one_time_lo"],
                     one_time_new_hi=cn["one_time_hi"], yearly_in_pr318=old.get("yearly_in_pr318", 0.0),
                     yearly_new=round(c["yearly_usd"] - old.get("yearly_in_pr318", 0.0), 2),
                     staff=s, lines=len(sel),
                     unpriced_lines=sum(1 for ln in sel if ln["one_time_usd"] is None and ln["yearly_usd"] is None),
                     priced_r18=sum(1 for ln in sel if ln.get("priced_r18")))
    out["by_group"] = by
    r18 = [ln for ln in f318 if ln.get("priced_r18")]
    out["priced_r18"] = dict(lines=len(r18), cash=acc(r18), staff=acc(r18, "staff"))
    return out


def vlm_only(bill: dict) -> dict:
    """handoffs.md's VLM-only placeholders, from the lines flagged vlm_only (round 17's list) and the 12 tray AirGradients."""
    hp = bill["handoff_placeholders"]
    ids = [x.split()[0] for x in hp["SAFETY_VLM_ONLY_ONE_TIME_USD"]["lines"]]
    lines = {ln["id"]: ln for ln in bill["lines"]}
    o, y = [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
    for i in ids:
        ln = lines[i]
        if i == "L351":                                   # 12 of the 23 AirGradients, as round 17 counted them
            share = 12.0 / 23.0
            for k, acc_ in (("one_time", o), ("yearly", y)):
                for j, v in enumerate(_part(ln, k, "cash")):
                    acc_[j] += v * share
            continue
        for k, acc_ in (("one_time", o), ("yearly", y)):
            m, lo, hi = _part(ln, k, "cash")
            acc_[0] += m
            acc_[1] += lo
            acc_[2] += hi
    return dict(one=[round(v, 2) for v in o], yearly=[round(v, 2) for v in y], ids=ids)


def main(check: bool = False) -> dict:
    bill = json.loads(BILL.read_text())
    if "before_r18" not in bill:
        bill["before_r18"] = dict(totals=copy.deepcopy(bill["totals"]),
                                  handoff_placeholders=copy.deepcopy(bill["handoff_placeholders"]),
                                  unpriced_lines=len(bill["unpriced"]))
    prices = json.loads(PRICES.read_text())
    bill, priced = merge(bill, prices)
    t = totals(bill)
    bill["totals"] = t
    f = t["pr318_floor"]
    hp = bill["handoff_placeholders"]
    hp["SAFETY_ONE_TIME_USD"] = dict(mid=f["one_time_usd"], lo=f["one_time_lo"], hi=f["one_time_hi"])
    hp["SAFETY_YEARLY_USD"] = dict(mid=f["yearly_usd"], lo=f["yearly_lo"], hi=f["yearly_hi"])
    s = t["pr318_floor_staff"]
    hp["SAFETY_STAFF_ONE_TIME_USD"] = dict(mid=s["one_time_usd"], lo=s["one_time_lo"], hi=s["one_time_hi"],
                                           note="round 18: staff time, priced at out/pricing_r18.json's rate; not in "
                                                "SAFETY_ONE_TIME_USD")
    hp["SAFETY_STAFF_YEARLY_USD"] = dict(mid=s["yearly_usd"], lo=s["yearly_lo"], hi=s["yearly_hi"],
                                         note="round 18: staff time a year; not in SAFETY_YEARLY_USD")
    v = vlm_only(bill)
    hp["SAFETY_VLM_ONLY_ONE_TIME_USD"].update(mid=v["one"][0], lo=v["one"][1], hi=v["one"][2])
    hp["SAFETY_VLM_ONLY_YEARLY_USD"].update(mid=v["yearly"][0], lo=v["yearly"][1], hi=v["yearly"][2])
    # the largest lines, recomputed
    f318 = [ln for ln in bill["lines"] if ln["where"] == "318" and ln["one_time_usd"]]
    bill["top_lines"] = [dict(line=ln["id"], item=ln["item"], topics=ln["topics"], one_time_usd=ln["one_time_usd"],
                              one_time_lo=ln["one_time_lo"], one_time_hi=ln["one_time_hi"],
                              in_pr318_before_batch=ln["in_pr318_before_batch"], priced_r18=bool(ln.get("priced_r18")))
                         for ln in sorted(f318, key=lambda ln: -ln["one_time_usd"])[:10]]
    rec = bill["reconciliation"]
    b0 = bill["before_r18"]["totals"]["pr318_floor"]
    rec["plus_priced_in_round_18"] = dict(lines=len(priced), one_time_usd=round(f["one_time_usd"] - b0["one_time_usd"], 2),
                                          yearly_usd=round(f["yearly_usd"] - b0["yearly_usd"], 2),
                                          staff_one_time_usd=s["one_time_usd"], staff_yearly_usd=s["yearly_usd"],
                                          note="cash; staff time apart (totals.pr318_floor_staff)")
    rec["equals_pr318_floor"] = dict(one_time_usd=f["one_time_usd"], yearly_usd=f["yearly_usd"])
    rec["pr318_floor_from_the_lines"] = dict(one_time_usd=f["one_time_usd"], yearly_usd=f["yearly_usd"])
    bill["conventions"]["round_18"] = (
        "the 102 lines round 17 left unpriced are priced from out/pricing_r18.json (midpoint of each line's low and "
        "high, as the others); cost_kind cash, staff or mixed; staff time (in-house hours at "
        f"{prices['conventions'].get('staff_rate', 'the rate in out/pricing_r18.json')}) is in totals.pr318_floor_staff, "
        "not in the cash totals; urls: the pages the figures are on")
    if not check:
        BILL.write_text(json.dumps(bill, indent=1, ensure_ascii=True) + "\n")
    b = bill["before_r18"]["totals"]["pr318_floor"]
    print(f"priced {len(priced)} lines; unpriced left: {len(bill['unpriced'])}")
    print(f"#318's floor, cash: one-time ${b['one_time_usd']:,.0f} -> ${f['one_time_usd']:,.0f} "
          f"(${f['one_time_lo']:,.0f}-{f['one_time_hi']:,.0f}); yearly ${b['yearly_usd']:,.0f} -> ${f['yearly_usd']:,.0f} "
          f"(${f['yearly_lo']:,.0f}-{f['yearly_hi']:,.0f})")
    print(f"#318's floor, staff time: one-time ${s['one_time_usd']:,.0f} (${s['one_time_lo']:,.0f}-{s['one_time_hi']:,.0f}); "
          f"yearly ${s['yearly_usd']:,.0f} (${s['yearly_lo']:,.0f}-{s['yearly_hi']:,.0f})")
    print(f"VLM-only: one-time {v['one']}, yearly {v['yearly']}")
    return bill


# ================================================================================================ safety/README.md
def money(mid, lo=None, hi=None, rng=True) -> str:
    """$12,345 ($10,000-14,000), as the README writes it; "-" for nothing."""
    if not mid:
        return "-"
    out = f"${mid:,.0f}"
    if rng and lo is not None and hi is not None:
        out += f" (${lo:,.0f}-{hi:,.0f})" if round(lo) != round(hi) else " (as given)"
    return out


def _row(cells) -> str:
    return "| " + " | ".join(cells) + " |"


def cut(text: str, n: int) -> str:
    """text up to n characters, cut at a word, with an ellipsis if it was cut."""
    text = (text or "").replace("|", "/")
    if len(text) <= n:
        return text
    return text[:n].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def readme(bill: dict) -> None:
    """Rewrite the bill's figures in safety/README.md from out/bill.json (the text round 17 wrote around them stays)."""
    path = HERE / "README.md"
    s = path.read_text()
    t, b0 = bill["totals"], bill["before_r18"]["totals"]
    f, st, bw, p344 = t["pr318_floor"], t["pr318_floor_staff"], t["pr318_floor_building_work_part"], t["pr344_building"]
    lines_s = s.split("\n")
    # 1. the short totals
    rep = {
        "| **#318's floor, all of it**": _row(["**#318's floor, all of it** (cash)",
                                                  f"**{money(f['one_time_usd'], rng=False)}** "
                                                  f"(${f['one_time_lo']:,.0f}-{f['one_time_hi']:,.0f})",
                                                  f"**{money(f['yearly_usd'], rng=False)}** "
                                                  f"(${f['yearly_lo']:,.0f}-{f['yearly_hi']:,.0f})"]),
        "| of which already in PR #318 before the batch |": _row(["of which already in PR #318 before the batch",
                                                                   money(f["one_time_in_pr318"], rng=False),
                                                                   money(f["yearly_in_pr318"], rng=False)]),
        "| of which new with the batch |": _row(["of which new with the batch",
                                                 f"{money(f['one_time_new'], rng=False)} "
                                                 f"(${f['one_time_new_lo']:,.0f}-{f['one_time_new_hi']:,.0f})",
                                                 money(f["yearly_new"], rng=False)]),
        "| of which building work (contractors' estimates) |": _row(
            ["of which building work (contractors' estimates)", money(bw["one_time_usd"], bw["one_time_lo"],
                                                                      bw["one_time_hi"]),
             money(bw["yearly_usd"], rng=False)]),
    }
    fo = t["electrical_fitout_not_safety"]
    staff_row = _row(["Staff time on #318's floor, priced in round 18 at the rates below (not in the cash totals)",
                      money(st["one_time_usd"], st["one_time_lo"], st["one_time_hi"]),
                      money(st["yearly_usd"], st["yearly_lo"], st["yearly_hi"])]) + "\n" + \
        _row(["The electrical fit-out #481 places (the bay, T1 and T2, the panelboards), priced in round 18, not a "
              "safety cost: not in the totals", money(fo["one_time_usd"], fo["one_time_lo"], fo["one_time_hi"]), "-"])
    out = []
    for ln in lines_s:
        key = next((k for k in rep if ln.startswith(k)), None)
        if key:
            out.append(rep[key])
            if key.startswith("| of which building work") and not any(x.startswith("| Staff time on #318") for x in lines_s):
                out.append(staff_row)
            continue
        if ln.startswith("| Staff time on #318") or ln.startswith("| The electrical fit-out #481 places"):
            if ln.startswith("| Staff time on #318"):
                out.append(staff_row)
            continue
        out.append(ln)
    s = "\n".join(out)
    # 2. the bullets under the short totals
    old_b = [x for x in s.split("\n") if x.startswith("- 102 lines on #318's floor have no price in any doc")
             or x.startswith("- Round 18 priced the lines")]
    left = len(bill["unpriced"])
    nfo = sum(1 for ln in bill["lines"] if ln["where"] == "fitout")
    r18 = bill["reconciliation"]["plus_priced_in_round_18"]     # round 18's own step (round 20 re-runs this)
    new_b = (f"- Round 18 priced the {bill['before_r18']['unpriced_lines']} lines round 17 had left without a price "
             f"([how, and what they came to](#priced-in-round-18)); {left or 'none'} "
             f"{'is' if left == 1 else 'are'} left unpriced. Cash rose by ${r18['one_time_usd']:,.0f} "
             f"one-time and ${r18['yearly_usd']:,.0f} a year. The staff time has its own row, "
             f"and {nfo} of the lines, the electrical fit-out, stay outside the totals as round 17 ruled.")
    for x in old_b:
        s = s.replace(x, new_b)
    ten = f["one_time_usd"] + 10 * f["yearly_usd"]
    ten_s = st["one_time_usd"] + 10 * st["yearly_usd"]
    oncall = next((ln for ln in bill["lines"] if ln["id"] == "L326"), None)
    oc = 10 * (oncall["yearly_usd"] or 0) if oncall else 0.0
    for x in [y for y in s.split("\n") if y.startswith("- Ten years of #318's floor")]:
        s = s.replace(x, f"- Ten years of #318's floor, *ours*: ${f['one_time_usd']:,.0f} one-time plus "
                         f"${10 * f['yearly_usd']:,.0f} of yearly costs, about ${ten:,.0f} in cash. Staff time adds about "
                         f"${ten_s:,.0f} over the ten years, ${oc:,.0f} of it someone on call round the clock while the "
                         f"lab runs lights-out (L326).")
    pr_there = f.get("one_time_in_pr318_priced_there", 0.0)
    un_there = f.get("one_time_in_pr318_unpriced_there", 0.0)
    for x in [y for y in s.split("\n") if y.startswith("- \"Already in PR #318\" is")]:
        s = s.replace(x, f"- \"Already in PR #318\" is ${pr_there:,.0f} priced in #318's bills (the Class D set, the ABC "
                         f"units, the O₂ monitors, two G1902s and their valves, the 23 AirGradients) and ${un_there:,.0f} "
                         "that #318 listed or drew but never priced (two floor drains and two plumbing runs, #371's two "
                         "hood-base cabinets, the battery pail; and, priced in round 18, the used-filter can and the O₂ "
                         "monitors' calibration kit).")
    # 3. the group table and its total row (only inside "## The combined bill": the topics table has 8 columns too)
    by = t["by_group"]
    out = []
    in_bill = False
    for ln in s.split("\n"):
        if ln.startswith("## "):
            in_bill = ln.startswith("## The combined bill")
        cells = [c.strip() for c in ln.strip().strip("|").split("|")] if ln.startswith("| ") and in_bill else []
        if len(cells) == 8 and cells[0] in by:
            g = by[cells[0]]
            what = cells[1]
            if g.get("priced_r18") and "round 18" not in what:
                what += f"; round 18 priced {g['priced_r18']} more"
            out.append(_row([cells[0], what, money(g["one_time_in_pr318"], rng=False),
                             money(g["one_time_new"], rng=False),
                             money(g["one_time_usd"], g["one_time_lo"], g["one_time_hi"]),
                             money(g["yearly_in_pr318"], rng=False), money(g["yearly_new"], rng=False),
                             money(g["yearly_usd"], g["yearly_lo"], g["yearly_hi"])]))
            continue
        if ln.startswith("| **#318's floor** |"):
            out.append(_row(["**#318's floor**", "", f"**{money(f['one_time_in_pr318'], rng=False)}**",
                             f"**{money(f['one_time_new'], rng=False)}**",
                             f"**{money(f['one_time_usd'], rng=False)}** (${f['one_time_lo']:,.0f}-{f['one_time_hi']:,.0f})",
                             f"**{money(f['yearly_in_pr318'], rng=False)}**", f"**{money(f['yearly_new'], rng=False)}**",
                             f"**{money(f['yearly_usd'], rng=False)}** (${f['yearly_lo']:,.0f}-{f['yearly_hi']:,.0f})"]))
            continue
        out.append(ln)
    s = "\n".join(out)
    # 4. the largest lines
    i0 = s.index("**The largest lines on #318's floor:**")
    i1 = s.index("### The arithmetic", i0)
    rows = ["**The largest lines on #318's floor:**", "", "| Line | Item | One-time | In #318? |", "| --- | --- | --- | --- |"]
    for tl in bill["top_lines"][:8]:
        src = ", ".join(tl["topics"])
        rows.append(_row([tl["line"], f"{cut(tl['item'], 80)} ({src})", money(tl["one_time_usd"], tl["one_time_lo"],
                                                                          tl["one_time_hi"]),
                          "yes, priced" if tl["in_pr318_before_batch"] == "priced" else
                          "listed, unpriced there" if tl["in_pr318_before_batch"] == "unpriced" else
                          "new, priced in round 18" if tl.get("priced_r18") else "new"]))
    s = s[:i0] + "\n".join(rows) + "\n\n" + s[i1:]
    # 5. the arithmetic
    rec = bill["reconciliation"]["plus_priced_in_round_18"]
    n_in = t["priced_r18"]["lines"]
    arow = _row([f"plus {n_in} of the {rec['lines']} lines round 17 left unpriced, priced in round 18 (cash; the staff "
                 f"time and the {rec['lines'] - n_in} fit-out lines apart)",
                 f"${rec['one_time_usd']:,.0f}", f"${rec['yearly_usd']:,.0f}"])
    s = "\n".join(x for x in s.split("\n") if not (x.startswith("| plus ") and "priced in round 18" in x))
    s = s.replace("| **= #318's floor** |", arow + "\n| **= #318's floor** |", 1)
    for x in [y for y in s.split("\n") if y.startswith("| **= #318's floor** |")]:
        s = s.replace(x, _row(["**= #318's floor**", f"**${f['one_time_usd']:,.0f}**", f"**${f['yearly_usd']:,.0f}**"]))
    # 6. the unpriced section -> priced in round 18
    i0 = s.index("### Unpriced") if "### Unpriced" in s else s.index("### Priced in round 18")
    i1 = s.index("## Questions", i0)
    s = s[:i0] + priced_section(bill) + "\n" + s[i1:]
    # 7. the placeholders for handoffs.md
    hp = bill["handoff_placeholders"]
    for key, text in (
            ("| `{SAFETY_ONE_TIME_USD}` |", f"{money(hp['SAFETY_ONE_TIME_USD']['mid'], hp['SAFETY_ONE_TIME_USD']['lo'], hp['SAFETY_ONE_TIME_USD']['hi'])}, #318's floor, de-duplicated, cash. Of it {money(f['one_time_in_pr318'], rng=False)} was already in PR #318. Round 18: plus {money(st['one_time_usd'], st['one_time_lo'], st['one_time_hi'])} of staff time"),
            ("| `{SAFETY_YEARLY_USD}` |", f"{money(hp['SAFETY_YEARLY_USD']['mid'], hp['SAFETY_YEARLY_USD']['lo'], hp['SAFETY_YEARLY_USD']['hi'])} a year, cash. Round 18: plus {money(st['yearly_usd'], st['yearly_lo'], st['yearly_hi'])} a year of staff time"),
            ("| `{SAFETY_VLM_ONLY_ONE_TIME_USD}` |", None), ("| `{SAFETY_VLM_ONLY_YEARLY_USD}` |", None)):
        for x in [y for y in s.split("\n") if y.startswith(key)]:
            if text is None:
                k = "SAFETY_VLM_ONLY_ONE_TIME_USD" if "ONE_TIME" in key else "SAFETY_VLM_ONLY_YEARLY_USD"
                v = hp[k]
                rest = x.split("|")[2].strip()
                rest = rest.split(": ", 1)[1] if ": " in rest else rest
                text = f"{money(v['mid'], v['lo'], v['hi'])}{' a year' if 'YEARLY' in k else ''}: {rest}"
            s = s.replace(x, f"{key} {text} |")
    path.write_text(s)


def priced_section(bill: dict) -> str:
    """### Priced in round 18: the conventions, the totals by group, the largest newly priced lines."""
    pr = json.loads(PRICES.read_text())
    c = pr["conventions"]
    t = bill["totals"]
    r18 = [ln for ln in bill["lines"] if ln.get("priced_r18")]
    out = ["### Priced in round 18", "",
           f"Round 17 left {bill['before_r18']['unpriced_lines']} lines on #318's floor without a price. Round 18 "
           "priced every one, at the same midpoint-and-range convention, from the pages linked in "
           "[`out/pricing_r18.json`](out/pricing_r18.json) and merged by [`price_r18.py`](price_r18.py) "
           "(each line's `urls`, `vendor`, `price_basis` and `cost_kind` in [`out/bill.json`](out/bill.json)).", ""]
    out += ["- **Staff time** (in-house hours: writing, inspecting, training, drills, on call) is priced by role and "
            "kept out of the cash totals, as round 17's yearly figure was \"before people's time\":",
            f"  - safety and administrative time at {c.get('staff_rate', '').split(' for ')[0]}: BLS OEWS May 2025, SOC 19-5011, the "
            "Provo-Orem median ($39.60) and 75th percentile ($51.32), times 1.511 for BYU's payroll benefit rate for "
            "regular staff (51.1 %, its 2025 rate sheet; BLS ECEC's private-college figure, 45.8 % of wages, is the "
            "cross-check);",
            f"  - {c.get('other_staff_rates', '')}.",
            "  - Where a doc gives no head count for a training, 3-6 people (the operator and cover, 1-4 remote operators "
            "or students).",
            f"- **Contractors:** electricians at {cut(c.get('contractors', ''), 200)}",
            "- **Already paid elsewhere, priced at $0 with the line that carries it:** the horn/strobes (in the fire-alarm "
            "work, L311), the cylinder chains (L196's brackets), the Shuttles' lowered disconnect handles (the isolation "
            "boards, L133), the on-call line L128 (the rota, L326) and three rules or records inside other lines. The "
            "sprinklers (L073) come with the building's shell; a building without them would add $4,600-32,400 for "
            "this floor's share.", ""]
    rows = ["| Group | Lines priced | Cash, one-time | Cash, yearly | Staff, one-time | Staff, yearly |",
            "| --- | --- | --- | --- | --- | --- |"]
    groups = {}
    for ln in r18:
        groups.setdefault("electrical fit-out (not a safety cost; outside the totals)" if ln["where"] == "fitout"
                          else ln["group"], []).append(ln)
    tot = [0, 0.0, 0.0, 0.0, 0.0]
    for g, sel in sorted(groups.items(), key=lambda kv: (kv[0].startswith("electrical fit-out"), -len(kv[1]))):
        if g.startswith("electrical fit-out"):
            rows.append(_row(["**in #318's totals**", f"**{tot[0]}**", f"**{money(tot[1], rng=False)}**",
                              f"**{money(tot[2], rng=False)}**", f"**{money(tot[3], rng=False)}**",
                              f"**{money(tot[4], rng=False)}**"]))
            fo_o = sum(_part(ln, "one_time", "cash")[0] for ln in sel)
            rows.append(_row([g, str(len(sel)), money(fo_o, rng=False), "-", "-", "-"]))
            tot = None
            continue
        cash_o = sum(_part(ln, "one_time", "cash")[0] for ln in sel)
        cash_y = sum(_part(ln, "yearly", "cash")[0] for ln in sel)
        st_o = sum(_part(ln, "one_time", "staff")[0] for ln in sel)
        st_y = sum(_part(ln, "yearly", "staff")[0] for ln in sel)
        tot = [tot[0] + len(sel), tot[1] + cash_o, tot[2] + cash_y, tot[3] + st_o, tot[4] + st_y]
        rows.append(_row([g, str(len(sel)), money(cash_o, rng=False), money(cash_y, rng=False), money(st_o, rng=False),
                          money(st_y, rng=False)]))
    if tot is not None:
        rows.append(_row(["**in #318's totals**", f"**{tot[0]}**", f"**{money(tot[1], rng=False)}**",
                          f"**{money(tot[2], rng=False)}**", f"**{money(tot[3], rng=False)}**",
                          f"**{money(tot[4], rng=False)}**"]))
    out += rows + [""]
    big = sorted(r18, key=lambda ln: -((ln["one_time_usd"] or 0) + 5 * (ln["yearly_usd"] or 0)))[:12]
    out += ["The largest of them (one-time, or yearly where that is what it costs):", "",
            "| Line | Item | Count | One-time | Yearly | Kind | Basis | Source |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for ln in big:
        src = " ".join(f"[{i + 1}]({u})" for i, u in enumerate(ln.get("urls") or []))
        out.append(_row([ln["id"], cut(ln["item"], 70) + (" *(fit-out, outside the totals)*" if ln["where"] == "fitout"
                                                           else ""),
                         str(ln.get("count") if ln.get("count") is not None else "-"),
                         money(ln["one_time_usd"], ln["one_time_lo"], ln["one_time_hi"]),
                         money(ln["yearly_usd"], ln["yearly_lo"], ln["yearly_hi"]), ln.get("cost_kind", ""),
                         cut((ln.get("price_basis") or "").replace("round 18: ", ""), 110), src]))
    left = bill["unpriced"]
    out += ["", f"Every other line, with its source, is in [`out/pricing_r18.json`](out/pricing_r18.json). "
                + (f"Left unpriced: {', '.join(u['line'] for u in left)}." if left else "No line is left unpriced.")]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    b = main(check="--check" in sys.argv)
    if "--check" not in sys.argv and "--no-readme" not in sys.argv:
        readme(b)
        print("-> safety/README.md")
