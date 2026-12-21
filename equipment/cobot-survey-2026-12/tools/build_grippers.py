"""Build ../grippers.csv and ../gripper_listings.csv from the curated rows in this folder.

    python3 equipment/cobot-survey-2026-12/tools/build_grippers.py

Inputs (one row per product or per listing, seen on 2026-12-21):
  grippers_raw.csv                 the catalog: makers' specs, new prices from US resellers, ROS 2 status
  gripper_listings_web_raw.csv     used listings outside eBay, read in a browser or by WebFetch
  gripper_listings_ebay_raw.csv    live eBay listings, read through 130point.com (eBay's own pages refused)

The fit columns use PR 318's numbers (vertical-lab/, branch claude/issue-303-20261103-1736 at fe6dc11):
the 2F-85 with its D405 wrist camera is 1.2 kg at the flange, so the camera and its mount are 0.3 kg; the
heaviest routine load is the atomizer powder container on its 0.9 kg fork, 5.3-6.8 kg
(notes/atom_latch_container.md).

`secondhand_*` counts listings that are active or sold, priced, for one gripper or tool alone, and not sold as new:
used, condition not stated, open box, unused or new surplus.
"""
import csv
import re
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
CATALOG = HERE / "grippers_raw.csv"
LISTINGS = [HERE / "gripper_listings_web_raw.csv", HERE / "gripper_listings_ebay_raw.csv"]
OUT_CATALOG = HERE.parent / "grippers.csv"
OUT_LISTINGS = HERE.parent / "gripper_listings.csv"

CAMERA_KG = 0.3          # PR 318: 2F-85 (0.9 kg) + D405 and mount = 1.2 kg
CONTAINER_KG = 6.8       # the powder container on its fork, full (PR 318, notes/atom_latch_container.md)
ARM_KG = {"ur12e": 12.5, "ur10e_10kg": 10.0}
HOLDS_PARTS = ("2-finger electric", "3-finger electric", "vacuum electric", "vacuum pneumatic", "magnetic")
USD_PER = {"USD": 1.0, "EUR": 1.0704, "GBP": 1.276, "CAD": 0.692}  # ECB, 16 Dec 2026, as build_listings.py

CATALOG_EXTRA = ["flange_kg_with_camera", "part_kg_left_ur12e", "part_kg_left_ur10e_10kg", "rated_kg",
                 "container_6p8kg", "new_low_usd", "secondhand_n", "secondhand_low_usd", "secondhand_median_usd"]
LISTING_EXTRA = ["price_usd_rounded", "single_unit", "new_low_usd", "pct_of_new_low"]


def num(s, hi=True):
    """First number in s; for a range like '0.9-1.3' the upper end (hi) or the lower end."""
    xs = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", (s or "").replace(",", ""))]
    if not xs:
        return None
    return max(xs[:2]) if hi else min(xs[:2])


def key(maker, model):
    """A matching key for a product: maker's first word plus the model's first token, normalized."""
    mk = (maker or "").split()[0].lower().strip(",")
    md = (model or "").split("(")[0].strip().upper()
    md = re.sub(r"\s+", " ", md)
    md = md.replace("FT 300-S", "FT 300").replace("HAND-E C10", "HAND-E C10")
    first = md.split(" ")[0] if not md.startswith(("FT 300", "HAND-E C10", "WRIST CAMERA", "3-FINGER")) else md
    if md.startswith("HAND-E") and not md.startswith("HAND-E C10"):
        first = "HAND-E"
    return f"{mk}:{first}"


def single_unit(r):
    """1 if the price buys one gripper or tool alone (with its own cables and kit), 0 for a bundle: an arm with a
    gripper, two products, a cell, an adapter or a unit sold for parts."""
    model = (r.get("model") or "").lower()
    inc = " ".join((r.get("included") or "", r.get("condition") or "")).lower()
    if re.search(r"\bur\d+e?\b|\bcobot\b|\barm\b|robot arm|\bcell\b|palletiz|weld", inc):
        return 0
    if any(x in model for x in (" + ", "(x2", "x2)", "dual", "combo")) or re.search(r"\(2\)|\b2x\b|\bdual\b|\bcombo\b|\btwo\b", inc):
        return 0
    if any(x in inc + " " + model for x in ("adapter", "for parts", "parts only", "lot of")):
        return 0
    return 1


def main():
    cat = list(csv.DictReader(open(CATALOG, newline="")))
    rows = []
    for path in LISTINGS:
        if path.exists():
            rows += list(csv.DictReader(open(path, newline="")))

    new_low = {}
    for c in cat:
        lo = num(c["new_price_usd"], hi=False)
        if lo is not None:
            new_low[key(c["maker"], c["model"])] = lo

    out_l = []
    for r in rows:
        cur = (r["currency"] or "").upper()
        usd = r["price_usd"]
        if not usd and r["price_local"] and cur in USD_PER:
            usd = round(float(r["price_local"]) * USD_PER[cur], 2)
        usd = float(usd) if usd not in ("", None) else None
        k = key(r["maker"], r["model"])
        nl = new_low.get(k)
        r = dict(r)
        r["price_usd"] = usd if usd is not None else ""
        r["price_usd_rounded"] = int(round(usd / 10.0) * 10) if usd is not None else ""
        r["single_unit"] = single_unit(r)
        r["new_low_usd"] = nl if nl is not None else ""
        r["pct_of_new_low"] = round(100 * usd / nl) if (usd is not None and nl and r["single_unit"]) else ""
        out_l.append(r)

    used = {}
    for r in out_l:
        if r["single_unit"] and r["price_usd"] != "" and r["status"] in ("active", "sold"):
            cond = (r["condition"] or "").lower()
            if re.search(r"^new\b|sold as new", cond) and "open box" not in cond and "surplus" not in cond:
                continue  # a unit sold as new by a reseller is a new price, not a second-hand one
            used.setdefault(key(r["maker"], r["model"]), []).append(float(r["price_usd"]))

    out_c = []
    for c in cat:
        c = dict(c)
        m = num(c["mass_kg"], hi=True)
        if c["kind"] in HOLDS_PARTS and m is not None:
            fl = round(m + CAMERA_KG, 2)
            c["flange_kg_with_camera"] = fl
            c["part_kg_left_ur12e"] = round(ARM_KG["ur12e"] - fl, 2)
            c["part_kg_left_ur10e_10kg"] = round(ARM_KG["ur10e_10kg"] - fl, 2)
        else:
            c["flange_kg_with_camera"] = c["part_kg_left_ur12e"] = c["part_kg_left_ur10e_10kg"] = ""
        pf, pff = num(c["payload_friction_kg"]), num(c["payload_formfit_kg"])
        rated = max([x for x in (pf, pff) if x is not None], default=None)
        c["rated_kg"] = rated if rated is not None else ""
        if c["kind"] not in HOLDS_PARTS:
            c["container_6p8kg"] = ""
        elif rated is None:
            c["container_6p8kg"] = "not rated"
        elif pf is not None and pf >= CONTAINER_KG:
            c["container_6p8kg"] = "yes, friction grip"
        elif pff is not None and pff >= CONTAINER_KG:
            c["container_6p8kg"] = "form-fit only"
        else:
            c["container_6p8kg"] = "no"
        lo = num(c["new_price_usd"], hi=False)
        c["new_low_usd"] = lo if lo is not None else ""
        u = sorted(used.get(key(c["maker"], c["model"]), []))
        c["secondhand_n"] = len(u)
        c["secondhand_low_usd"] = round(u[0]) if u else ""
        c["secondhand_median_usd"] = round(statistics.median(u)) if u else ""
        out_c.append(c)

    cols_c = list(cat[0].keys()) + CATALOG_EXTRA
    with open(OUT_CATALOG, "w", newline="") as fh:
        w = csv.DictWriter(fh, cols_c)
        w.writeheader()
        w.writerows(out_c)
    cols_l = list(rows[0].keys())
    for extra in [c for r in rows for c in r.keys()]:
        if extra not in cols_l:
            cols_l.append(extra)
    cols_l += LISTING_EXTRA
    out_l.sort(key=lambda r: (r["maker"], r["model"], r["status"] != "active", float(r["price_usd"] or 1e9)))
    with open(OUT_LISTINGS, "w", newline="") as fh:
        w = csv.DictWriter(fh, cols_l)
        w.writeheader()
        w.writerows(out_l)
    print(f"{len(out_c)} products -> {OUT_CATALOG.name}; {len(out_l)} listings, "
          f"{sum(1 for r in out_l if r['single_unit'] and r['price_usd'] != '')} priced single units -> {OUT_LISTINGS.name}")


if __name__ == "__main__":
    main()
