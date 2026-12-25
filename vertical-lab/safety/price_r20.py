"""Round 20 (#303, PR #318): the gallery glazing repriced for the one rack bay it now fills, and the bill's totals.

Sterling, 2026-12-02: "The gallery glazing's price. It's still the first proposal's 175 ft², but the glass now fills one
rack bay. Reprice it, and carry the change through the bill, safety/README.md and the hand-offs."

The first proposal glazed 6 m x 2.74 m of the lab's west wall, its staff door included: about 175 ft² at $45-80/ft²
framed ($8,000-14,000), or $150-300/ft² fire-rated ($26,000-53,000). As settled (placements/visitors.tsv, round 19) the
glass fills rack W's bay 0: about 2.67 x 2.14 m (61 ft²) from a 0.6 m sill, in a storefront frame with one staff door.
This prices that at the same rates, the glass and a 3 x 7 ft staff door (21 ft²) as the first proposal priced its door
inside its 175 ft²: 82 ft². Every total is recomputed from the lines with price_r18.totals(), from round 17's totals as
round 18 did (so nothing is counted twice), and the reconciliation gets a round-20 step:

    python3 safety/price_r20.py            # out/bill.json and safety/README.md's figures updated; prints what moved
    python3 safety/price_r20.py --check    # recompute only, change nothing
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import price_r18 as P

HERE = Path(__file__).resolve().parent
LINE = "L329"                              # out/bill.json: "gallery-glazing", visitors.md §8
GLASS_FT2 = 61.0                           # about 2.67 x 2.14 m of glass (visitors.tsv; 5.71 m²)
DOOR_FT2 = 21.0                            # one 3 x 7 ft staff door in the storefront frame (ours)
RATE = (45.0, 80.0)                        # $/ft², framed interior glass ((snippet): Doors22), as the first proposal
RATE_FIRE = (150.0, 300.0)                 # $/ft², fire-rated ((snippet): LatestCost): visitors.md's question 1
URLS = ["https://doors22.com/how-much-do-glass-office-walls-cost/",
        "https://latestcost.com/fire-rated-glass-cost-per-square-foot/"]
ARITH = "| plus the gallery glazing repriced in round 20"


def figures() -> dict:
    ft2 = GLASS_FT2 + DOOR_FT2
    return dict(ft2=ft2, lo=ft2 * RATE[0], hi=ft2 * RATE[1], mid=P._mid(ft2 * RATE[0], ft2 * RATE[1]),
                fire_lo=ft2 * RATE_FIRE[0], fire_hi=ft2 * RATE_FIRE[1],
                glass_lo=GLASS_FT2 * RATE[0], glass_hi=GLASS_FT2 * RATE[1])


def reprice(bill: dict) -> dict:
    """L329 at one bay's glass and the staff door (once: the first proposal's figures are kept as before_r20)."""
    ln = next(x for x in bill["lines"] if x["id"] == LINE)
    g = figures()
    if "before_r20" not in ln:
        ln["before_r20"] = {k: ln.get(k) for k in ("item", "one_time_usd", "one_time_lo", "one_time_hi", "unit_usd",
                                                    "price_basis", "note")}
    b0 = ln["before_r20"]
    ln["item"] = "Gallery glazing, one rack bay: about 2.67 × 2.14 m of glass (61 ft²), framed, with a staff door"
    ln["one_time_usd"], ln["one_time_lo"], ln["one_time_hi"] = g["mid"], g["lo"], g["hi"]
    ln["unit_usd"] = g["mid"]
    ln["price_basis"] = (f"round 20: snippet, ${RATE[0]:.0f}-{RATE[1]:.0f}/ft² framed interior glass (Doors22), as the "
                         f"first proposal: {GLASS_FT2:.0f} ft² of glass and a 3 x 7 ft staff door ({DOOR_FT2:.0f} ft²), "
                         f"{g['ft2']:.0f} ft²")
    ln["urls"] = URLS
    ln["note"] = ((b0.get("note") + " " if b0.get("note") else "") +
                  f"Round 20: repriced from the first proposal's 6 m x 2.74 m wall, door included (about 175 ft², "
                  f"${b0['one_time_lo']:,.0f}-{b0['one_time_hi']:,.0f}), for the glass as settled in rack W's bay 0 "
                  f"(placements/visitors.tsv). The glass alone is ${g['glass_lo']:,.0f}-{g['glass_hi']:,.0f}. "
                  f"Fire-rated, if the west wall is a fire barrier: ${g['fire_lo']:,.0f}-{g['fire_hi']:,.0f} at "
                  f"${RATE_FIRE[0]:.0f}-{RATE_FIRE[1]:.0f}/ft² (not in the totals). Doors22's page itself, read "
                  "2026-12-02, gives $100-300 a linear foot installed instead (about $900-2,600 for the bay's 8.75 ft), "
                  "so the rate is on the high side.")
    ln["repriced_r20"] = True
    return ln


def recompute(bill: dict) -> dict:
    """price_r18.totals() from round 17's totals, as round 18 ran it, so a re-run counts nothing twice."""
    b = dict(bill)
    b["totals"] = copy.deepcopy(bill["before_r18"]["totals"])
    return P.totals(b)


def main(check: bool = False) -> dict:
    bill = json.loads(P.BILL.read_text())
    old = copy.deepcopy(bill["totals"])
    if "plus_repriced_in_round_20" not in bill["reconciliation"]:
        # the recompute alone has to give round 18's totals back before anything moves
        same = recompute(bill)
        assert json.dumps(same, sort_keys=True) == json.dumps(old, sort_keys=True), "round 18's totals don't recompute"
        bill["before_r20"] = dict(totals=old, handoff_placeholders=copy.deepcopy(bill["handoff_placeholders"]))
    ln = reprice(bill)
    t = recompute(bill)
    bill["totals"] = t
    f, s = t["pr318_floor"], t["pr318_floor_staff"]
    hp = bill["handoff_placeholders"]
    hp["SAFETY_ONE_TIME_USD"].update(mid=f["one_time_usd"], lo=f["one_time_lo"], hi=f["one_time_hi"])
    hp["SAFETY_YEARLY_USD"].update(mid=f["yearly_usd"], lo=f["yearly_lo"], hi=f["yearly_hi"])
    v = P.vlm_only(bill)
    hp["SAFETY_VLM_ONLY_ONE_TIME_USD"].update(mid=v["one"][0], lo=v["one"][1], hi=v["one"][2])
    hp["SAFETY_VLM_ONLY_YEARLY_USD"].update(mid=v["yearly"][0], lo=v["yearly"][1], hi=v["yearly"][2])
    f318 = [x for x in bill["lines"] if x["where"] == "318" and x["one_time_usd"]]
    bill["top_lines"] = [dict(line=x["id"], item=x["item"], topics=x["topics"], one_time_usd=x["one_time_usd"],
                              one_time_lo=x["one_time_lo"], one_time_hi=x["one_time_hi"],
                              in_pr318_before_batch=x["in_pr318_before_batch"], priced_r18=bool(x.get("priced_r18")))
                         for x in sorted(f318, key=lambda x: -x["one_time_usd"])[:10]]
    b0 = ln["before_r20"]
    rec = bill["reconciliation"]
    rec["plus_repriced_in_round_20"] = dict(
        lines=1, line=LINE, one_time_usd=round(ln["one_time_usd"] - b0["one_time_usd"], 2),
        one_time_lo=round(ln["one_time_lo"] - b0["one_time_lo"], 2),
        one_time_hi=round(ln["one_time_hi"] - b0["one_time_hi"], 2), yearly_usd=0.0,
        note="the gallery glazing: one rack bay of glass and the staff door (82 ft²) instead of the first proposal's "
             "175 ft² wall")
    rec["equals_pr318_floor"] = dict(one_time_usd=f["one_time_usd"], yearly_usd=f["yearly_usd"])
    rec["pr318_floor_from_the_lines"] = dict(one_time_usd=f["one_time_usd"], yearly_usd=f["yearly_usd"])
    bill["conventions"]["round_20"] = ("L329, the gallery glazing, repriced for one rack bay of glass and its staff door "
                                       "(price_r20.py); the totals recomputed from round 17's as round 18 did")
    o = bill["before_r20"]["totals"]["pr318_floor"]
    print(f"{LINE}: ${b0['one_time_usd']:,.0f} (${b0['one_time_lo']:,.0f}-{b0['one_time_hi']:,.0f}) -> "
          f"${ln['one_time_usd']:,.0f} (${ln['one_time_lo']:,.0f}-{ln['one_time_hi']:,.0f})")
    print(f"#318's floor, cash: one-time ${o['one_time_usd']:,.2f} (${o['one_time_lo']:,.0f}-{o['one_time_hi']:,.0f}) -> "
          f"${f['one_time_usd']:,.2f} (${f['one_time_lo']:,.0f}-{f['one_time_hi']:,.0f}); new with the batch "
          f"${f['one_time_new']:,.0f}; yearly ${f['yearly_usd']:,.0f} (unchanged: {f['yearly_usd'] == o['yearly_usd']})")
    print(f"building work part: ${t['pr318_floor_building_work_part']['one_time_usd']:,.0f}; visitors: "
          f"${t['by_group']['visitors']['one_time_usd']:,.0f}; staff unchanged: "
          f"{s == bill['before_r20']['totals']['pr318_floor_staff']}; VLM-only {v['one']}")
    if not check:
        P.BILL.write_text(json.dumps(bill, indent=1, ensure_ascii=True) + "\n")
    return bill


def readme(bill: dict) -> None:
    """price_r18.readme() for the figures it writes, then the arithmetic's round-20 step (kept below round 18's)."""
    path = HERE / "README.md"
    path.write_text("\n".join(x for x in path.read_text().split("\n") if not x.startswith(ARITH)))
    P.readme(bill)
    r = bill["reconciliation"]["plus_repriced_in_round_20"]
    row = P._row([f"{ARITH[2:]}: one rack bay of glass and the staff door, 82 ft², not the first proposal's 175 ft²",
                  f"-${-r['one_time_usd']:,.0f}" if r["one_time_usd"] < 0 else f"${r['one_time_usd']:,.0f}", ""])
    s = path.read_text()
    path.write_text(s.replace("| **= #318's floor** |", row + "\n| **= #318's floor** |", 1))


if __name__ == "__main__":
    b = main(check="--check" in sys.argv)
    if "--check" not in sys.argv:
        readme(b)
        print("-> safety/README.md")
