"""Build ../used_listings.csv from listings_raw.csv (the curated rows, one per listing seen on 2026-12-17).

The first 33 columns are the twin's used-market columns (vertical-lab/out/twin6/market/listings.csv on
claude/twin-round6, PR 427 / PR 429), filled the way twin/market6.py fills them, so round 6 can read these rows
as station `units`, component `arm`. The columns after them are this survey's own.

    python3 equipment/cobot-survey-2026-12/tools/build_listings.py
"""
import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "listings_raw.csv"
OUT = HERE.parent / "used_listings.csv"

TWIN_COLS = ("station,component,match,title,source,url,price,currency,price_usd,price_kind,condition,condition_evidence,"
             "cond_label,warranty,year,location,region,dist_km,seller_type,seller,availability,delivery_terms,weight_kg,"
             "date_seen,detail_read,shot,keep,dup_of,reason,ship_class,freight_rigging_usd,lead_w_est,in_price_stats").split(",")
EXTRA_COLS = ("model,payload_rating_kg,payload_evidence,status,listing_type,price_usd_rounded,shipping,control_box,"
              "teach_pendant,cables,addons,hours,polyscope,returns,listing_date,notes").split(",")

# ECB reference rates for 16 Dec 2026 (api.frankfurter.dev): USD per unit of each currency.
USD_PER = {"USD": 1.0, "EUR": 1.0704, "GBP": 1.276, "CAD": 1.0704 / 1.5461, "CHF": 1.1478}
NEW_USD = 45_000          # the twin's new price for `units:arm` (new.csv: UR12e, Vention list $44,636)
PLAUSIBLE = (0.02, 1.5)   # twin/market6.py: outside this fraction of new, a price is a part, a placeholder or a bundle
# twin/market6.py, class `machine_light` ("a crated robot or AMR, 100-300 kg")
FREIGHT_NA, FREIGHT_OVERSEAS = 1_000, 3_500
LEAD_HANDLING = {"dealer": 1.0, "refurbisher": 2.0, "auction": 2.0, "broker": 1.5}
LEAD_TRANSIT = {"NA": 1.0, "overseas": 6.0}

PROVO = (40.2338, -111.6585)
PLACES = {  # approximate city (or state) centers for the distance from Provo, UT
    "lockport, ny": (43.17, -78.69), "imlay city, mi": (43.02, -83.08), "gilbert, ia": (42.11, -93.65),
    "chicago, il": (41.88, -87.63), "illinois": (41.88, -87.63), "elk grove village, il": (42.00, -87.97),
    "libertyville, il": (42.28, -87.95), "euclid, oh": (41.59, -81.53), "milwaukee, wi": (43.04, -87.91),
    "los angeles, ca": (34.05, -118.24), "maitland, fl": (28.63, -81.36), "florida": (28.54, -81.38),
    "phoenix, az": (33.45, -112.07), "pennsylvania": (40.27, -76.88), "charlotte, nc": (35.23, -80.84),
    "terrebonne, qc": (45.70, -73.65),
}
ARM_WEIGHT = {"UR10e": 33.5, "UR12e": 33.5, "UR10 (CB3)": 28.9, "UR16e": 33.1}


def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def region(country):
    c = (country or "").strip().lower()
    if c in ("usa", "us", "united states"):
        return "US"
    if c in ("canada", "ca"):
        return "CA"
    return "overseas" if c else ""


def dist(loc, reg):
    if reg not in ("US", "CA"):
        return ""
    l = (loc or "").lower().replace(", usa", "").replace(", canada", "").strip()
    for k, v in PLACES.items():
        if l.startswith(k) or k == l:
            return round(km(PROVO, v))
    return ""


def twin_seller_type(r):
    """seller_type as the twin labels it: market6.seller_kind() reads 'auction', 'refurbisher' and 'broker' out of
    this text, and the twin files every Exapro seller under 'broker (Exapro)'."""
    s = r["seller_type"] or ""
    if r["source"] == "exapro" and "broker" not in s.lower():
        return (s + ", via " if s else "") + "broker (Exapro)"
    return s


def seller_kind(r):
    s = (r["seller_type"] or "").lower()
    if "auction" in s or "bid" in (r["price_kind"] or ""):
        return "auction"
    if "refurb" in s or (r["condition"] or "").lower().startswith("refurb"):
        return "refurbisher"
    if "broker" in s or r["source"] == "exapro":
        return "broker"
    return "dealer"


def condition(r):
    c = (r["condition"] or "").lower()
    w = (r["warranty"] or "").lower()
    has_w = bool(w) and not any(x in w for x in ("not stated", "none", "no warranty", "optional", "n/a"))
    if "refurb" in c:
        return "refurbished_warranty" if has_w else "refurbished"
    if c.startswith("new") or "never used" in c or "brand new" in c:
        return "new_surplus"
    if "as is" in c or "as-is" in c:
        return "as_is_tested" if "tested" in c else "as_is"
    if has_w:
        return "warranty"
    if "tested" in c or "fully functional" in c:
        return "tested"
    if seller_kind(r) == "auction" and not c:
        return "as_is"
    return "used"


def match(r):
    m = r["model"]
    if m == "UR12e" or (m == "UR10e" and r["payload_rating"] == "12.5"):
        return "exact"
    if m.startswith(("UR10", "UR12", "UR16", "UR15")):
        return "family"
    return ""


def is_system(r):
    t = " ".join((r["title"], r["addons"], r["notes"])).lower()
    return any(x in t for x in ("cell", "weld", "palletiz", "packer", "7th axis", "7th-axis", "spray"))


def main():
    rows = list(csv.DictReader(open(RAW, newline="")))
    out = []
    for r in rows:
        reg = region(r["country"])
        cur = (r["currency"] or "").upper()
        price = float(r["price"]) if r["price"] else None
        usd = round(price * USD_PER[cur], 2) if price is not None and cur in USD_PER else None
        kind = seller_kind(r)
        na_or_ov = "overseas" if reg == "overseas" else "NA"
        d = dist(r["location"], reg)
        # as twin/market6.py's freight() and lead_of(): a listing with no location is costed as North American
        if reg == "overseas":
            freight = FREIGHT_OVERSEAS
        else:
            scale = 1.0 if d == "" else (0.7 if d < 1000 else 1.0 if d < 2500 else 1.25)
            freight = round(FREIGHT_NA * scale)
        lead = LEAD_HANDLING[kind] + LEAD_TRANSIT[na_or_ov]
        m = match(r)
        keep = r["keep"] or "1"
        reason = r["reason"]
        if not m and keep == "1":
            keep, reason = "0", reason or "not an arm (a part or a service), kept for the record"
        price_kind = r["price_kind"] or ("on request" if not r["price"] else "asking")
        if is_system(r) and price_kind in ("asking", "sold", "starting bid"):
            price_kind += " (whole system)"  # the price buys a cell or package, not the arm: twin/market6.py skips it
        # as twin/market6.py's in_stats(): an asking, sold or starting price, plausible against the new price
        in_stats = int(
            keep == "1" and usd is not None and price_kind in ("asking", "sold", "starting bid")
            and PLAUSIBLE[0] * NEW_USD <= usd <= PLAUSIBLE[1] * NEW_USD
        )
        avail = r["status"]
        if "in stock" in (r["notes"] or "").lower():
            avail = (avail + "; " + r["notes"].split(";")[0]).strip("; ")
        row = {
            "station": "units", "component": "arm", "match": m, "title": r["title"], "source": r["source"],
            "url": r["url"], "price": r["price"], "currency": cur, "price_usd": usd if usd is not None else "",
            "price_kind": price_kind,
            "condition": condition(r), "condition_evidence": r["condition"], "cond_label": r["condition"],
            "warranty": r["warranty"], "year": r["serial_year"], "location": r["location"], "region": reg,
            "dist_km": d, "seller_type": twin_seller_type(r), "seller": r["seller"], "availability": avail,
            "delivery_terms": r["shipping"], "weight_kg": ARM_WEIGHT.get(r["model"], ""), "date_seen": r["date_seen"],
            "detail_read": r["detail_read"], "shot": "", "keep": keep, "dup_of": r["dup_of"], "reason": reason,
            "ship_class": "machine_light", "freight_rigging_usd": freight, "lead_w_est": lead, "in_price_stats": in_stats,
            "model": r["model"], "payload_rating_kg": r["payload_rating"], "payload_evidence": r["payload_evidence"],
            "status": r["status"], "listing_type": r["listing_type"],
            "price_usd_rounded": int(round(usd / 100.0) * 100) if usd is not None else "",
            "shipping": r["shipping"], "control_box": r["control_box"], "teach_pendant": r["teach_pendant"],
            "cables": r["cables"], "addons": r["addons"], "hours": r["hours"], "polyscope": r["polyscope"],
            "returns": r["returns"], "listing_date": r["listing_date"], "notes": r["notes"],
        }
        out.append(row)
    order = {"exact": 0, "family": 1, "": 2}
    out.sort(key=lambda x: (x["keep"] != "1", order[x["match"]], x["region"] not in ("US", "CA"),
                            x["price_usd"] == "", float(x["price_usd"] or 0)))
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, TWIN_COLS + EXTRA_COLS)
        w.writeheader()
        w.writerows(out)
    kept = [x for x in out if x["keep"] == "1"]
    print(f"{len(out)} rows, {len(kept)} kept, {sum(x['in_price_stats'] for x in out)} in price stats -> {OUT.name}")


if __name__ == "__main__":
    main()
