"""Round 6c's market: issue 424's survey (out/twin6/market/, 2026-11-27) refreshed on 2026-12-05.

    python -I out/twin6/market6c/fold.py NEW_LISTINGS.csv [SOURCES.csv]
    # again: python -I out/twin6/market6c/fold.py <(xz -dc out/twin6/market6c/refresh_2026-12-05.csv.xz) \
    #            out/twin6/market6c/sources_refresh.csv

Reads the refresh's listings (one row per listing, the survey's raw fields: station, component, match, title, source,
url, price, currency, price_usd, price_kind, condition, condition_evidence, warranty, year, location, region,
seller_type, seller, availability, delivery_terms, date_seen, note) and folds them into this folder's
``listings.csv``, starting each time from round 6's 1,220 listings (``out/twin6/market/listings.csv``), in the survey's
layout:

* the values the refresh wrote its own way are put in the survey's words (``substitute`` -> ``sub``, ``on_request``
  -> ``on request``, a best offer or buy-it-now -> ``asking``, a component ``-`` -> none, a listing that says nothing
  of its condition -> ``used``);
* a listing already in the survey (the same URL) is the same listing seen again: its row keeps its place, and takes
  the refresh's date, price and condition where the refresh has them (``refreshed``); a URL the refresh found twice
  is kept once;
* the derived fields are round 6's (twin/market6.py): the region from the location where the refresh left it blank,
  the distance from Provo (great circle, from the state's or province's centre: coarser than the sites' own distances
  round 6 used, enough for the freight bands and the drive), the shipping class (the station's), freight, the lead
  estimate and whether the price counts.

Then ``summary.csv`` and ``summary.json`` are rebuilt (``market6.build``) and the sources are written to
``sources_refresh.csv``. Prints what changed. Nothing is fetched here. Everything downstream is simulated.
"""
from __future__ import annotations

import csv
import math
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(__import__("os").environ.get("TWIN_ROOT") or HERE.parents[2])
DATE = "2026-12-05"
PROVO = (40.2338, -111.6585)
US = {"AL": (32.8, -86.8), "AK": (61.2, -149.9), "AZ": (33.4, -112.0), "AR": (34.9, -92.4), "CA": (36.8, -119.4),
      "CO": (39.6, -105.0), "CT": (41.6, -72.7), "DE": (39.2, -75.5), "DC": (38.9, -77.0), "FL": (28.1, -81.7),
      "GA": (33.5, -84.1), "HI": (21.3, -157.8), "ID": (43.7, -116.2), "IL": (41.6, -88.2), "IN": (39.8, -86.2),
      "IA": (41.9, -93.4), "KS": (38.6, -97.4), "KY": (37.9, -85.3), "LA": (30.6, -91.5), "ME": (44.3, -69.8),
      "MD": (39.1, -76.7), "MA": (42.3, -71.4), "MI": (42.7, -84.0), "MN": (45.0, -93.4), "MS": (32.5, -89.9),
      "MO": (38.6, -91.9), "MT": (46.5, -110.5), "NE": (41.1, -97.0), "NV": (37.5, -116.0), "NH": (43.0, -71.5),
      "NJ": (40.4, -74.4), "NM": (35.0, -106.4), "NY": (41.6, -74.6), "NC": (35.6, -79.4), "ND": (47.0, -98.0),
      "OH": (40.4, -82.8), "OK": (35.6, -97.3), "OR": (44.9, -122.6), "PA": (40.6, -77.4), "RI": (41.8, -71.4),
      "SC": (34.1, -81.1), "SD": (43.9, -98.0), "TN": (35.8, -86.6), "TX": (30.9, -97.2), "UT": (40.6, -111.9),
      "VT": (44.3, -72.7), "VA": (37.8, -77.8), "WA": (47.4, -122.0), "WV": (38.6, -80.6), "WI": (43.6, -88.7),
      "WY": (42.8, -106.6), "PR": (18.4, -66.1)}
CA = {"AB": (52.3, -113.8), "BC": (49.3, -122.9), "MB": (49.9, -97.1), "NB": (46.1, -65.6), "NL": (47.6, -52.8),
      "NS": (44.7, -63.6), "ON": (43.8, -79.6), "QC": (45.6, -73.6), "SK": (51.2, -106.1), "PE": (46.3, -63.1)}
NAMES = {"alabama": "AL", "alaska": "AK", "arizona": "AZ", "arkansas": "AR", "california": "CA", "colorado": "CO",
         "connecticut": "CT", "delaware": "DE", "florida": "FL", "georgia": "GA", "hawaii": "HI", "idaho": "ID",
         "illinois": "IL", "indiana": "IN", "iowa": "IA", "kansas": "KS", "kentucky": "KY", "louisiana": "LA",
         "maine": "ME", "maryland": "MD", "massachusetts": "MA", "michigan": "MI", "minnesota": "MN",
         "mississippi": "MS", "missouri": "MO", "montana": "MT", "nebraska": "NE", "nevada": "NV",
         "new hampshire": "NH", "new jersey": "NJ", "new mexico": "NM", "new york": "NY", "north carolina": "NC",
         "north dakota": "ND", "ohio": "OH", "oklahoma": "OK", "oregon": "OR", "pennsylvania": "PA",
         "rhode island": "RI", "south carolina": "SC", "south dakota": "SD", "tennessee": "TN", "texas": "TX",
         "utah": "UT", "vermont": "VT", "virginia": "VA", "washington": "WA", "west virginia": "WV",
         "wisconsin": "WI", "wyoming": "WY", "district of columbia": "DC", "puerto rico": "PR",
         "alberta": "AB", "british columbia": "BC", "manitoba": "MB", "new brunswick": "NB", "newfoundland": "NL",
         "nova scotia": "NS", "ontario": "ON", "quebec": "QC", "québec": "QC", "saskatchewan": "SK",
         "prince edward island": "PE"}
ABROAD = ("germany", "united kingdom", " uk", "england", "france", "italy", "spain", "netherlands", "belgium",
          "switzerland", "austria", "poland", "czech", "sweden", "denmark", "finland", "norway", "ireland", "china",
          "japan", "korea", "taiwan", "india", "singapore", "malaysia", "thailand", "israel", "turkey", "australia",
          "mexico", "brazil", "portugal", "hungary", "romania", "slovakia", "slovenia", "lithuania", "latvia",
          "estonia", "ukraine", "vietnam", "hong kong", "philippines", "indonesia", "south africa", "uae", "dubai",
          "europe", "deutschland", "greece", "bulgaria", "croatia", "serbia", "new zealand")
MATCH = {"substitute": "sub", "sub": "sub", "exact": "exact", "family": "family"}
KIND = {"on_request": "on request", "on request": "on request", "asking": "asking", "best_offer": "asking",
        "buy_it_now": "asking", "sold": "sold", "starting_bid": "starting bid", "starting bid": "starting bid",
        "current_bid": "current bid", "current bid": "current bid", "": "on request"}
COND = {"as_is", "as_is_tested", "used", "tested", "refurbished", "refurbished_warranty", "warranty", "new_surplus",
        "parts"}


def km(a, b) -> float:
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))


def place(loc: str):
    """(region, state or province) from a location string, as far as it says."""
    s = (loc or "").strip()
    low = " " + s.lower() + " "
    canada = "canada" in low
    for tok in re.findall(r"\b([A-Z]{2})\b", s):
        if tok in CA:                       # no province shares a US state's letters
            return "CA", tok
        if not canada and tok in US:
            return "US", tok
    for name, ab in sorted(NAMES.items(), key=lambda kv: -len(kv[0])):
        if re.search(r"\b" + re.escape(name) + r"\b", low):
            return ("CA" if ab in CA else "US"), ab
    if canada:
        return "CA", None
    if re.search(r"\b(usa|united states|u\.s\.a?\.?)(\s|$|,)", low) or re.search(r",\s*us\s*$", low.strip()):
        return "US", None
    if any(a in low for a in ABROAD):
        return "overseas", None
    return "", None


def main(argv):
    sys.path.insert(0, str(ROOT))
    from twin import market6 as M
    src = Path(argv[0])
    new_rows = list(csv.DictReader(src.open(newline="")))
    lst_p = HERE / "listings.csv"
    with (ROOT / "out/twin6/market/listings.csv").open(newline="") as fh:     # round 6's survey: a fold is repeatable
        rd = csv.DictReader(fh)
        cols = list(rd.fieldnames)
        old = list(rd)
    if "refreshed" not in cols:
        cols.append("refreshed")
    stations = {(n["station"], n.get("component") or ""): n for n in csv.DictReader((HERE / "new.csv").open())}
    by_url = {r["url"]: r for r in old}
    seen, added, refreshed, dropped = set(), [], 0, Counter()
    for r in new_rows:
        comp = (r.get("component") or "").strip()
        comp = "" if comp in ("-", "(station)") else comp
        key = (r["station"].strip(), comp)
        if key not in stations:
            dropped[f"no such station/component {key}"] += 1
            continue
        url = (r.get("url") or "").strip()
        if not url or url in seen:
            dropped["no url or found twice"] += 1
            continue
        seen.add(url)
        kind = KIND.get((r.get("price_kind") or "").strip().lower())
        cond = (r.get("condition") or "").strip() or "used"
        match = MATCH.get((r.get("match") or "").strip().lower())
        if kind is None or cond not in COND or match is None:
            dropped[f"value outside the survey's words: {r.get('price_kind')}/{cond}/{r.get('match')}"] += 1
            continue
        price_usd = M._f(r.get("price_usd"))
        if url in by_url:                              # seen again: refresh the survey's own row
            o = by_url[url]
            o["date_seen"] = r.get("date_seen") or DATE
            o["refreshed"] = DATE
            if price_usd:
                o.update(price=r.get("price", ""), currency=r.get("currency", ""), price_usd=f"{price_usd:g}",
                         price_kind=kind)
            if (r.get("condition") or "").strip():
                o["condition"] = cond
            refreshed += 1
            continue
        reg, st = place(r.get("location", ""))
        region = (r.get("region") or "").strip()
        region = region if region in ("US", "CA", "overseas") else reg
        d = None
        if region == "US" and st in US:
            d = km(PROVO, US[st])
        elif region == "CA" and st in CA:
            d = km(PROVO, CA[st])
        n = stations[key]
        wt = n["wt"]
        row = {c: "" for c in cols}
        row.update({k: (r.get(k) or "").strip() for k in ("title", "source", "url", "price", "currency",
                                                          "condition_evidence", "warranty", "year", "location",
                                                          "seller_type", "seller", "availability", "delivery_terms")})
        row.update(station=key[0], component=comp, match=match, price_usd=f"{price_usd:g}" if price_usd else "",
                   price_kind=kind, condition=cond, cond_label=cond, region=region,
                   dist_km=round(d) if d is not None else "", date_seen=r.get("date_seen") or DATE,
                   detail_read="True", keep="1", reason=(r.get("note") or "").strip()[:300], ship_class=wt,
                   refreshed=f"new {DATE}")
        row["freight_rigging_usd"] = M.freight(wt, region, d)
        row["lead_w_est"] = round(M.lead_of(row, wt), 2)
        row["in_price_stats"] = int(M.in_stats(row, M._f(n["new_usd_each"])))
        added.append(row)
    with lst_p.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for r in old + added:
            w.writerow({c: r.get(c, "") for c in cols})
    if len(argv) > 1:                                  # the refresh's sources, as it wrote them
        srows = list(csv.DictReader(Path(argv[1]).open(newline="")))
        with (HERE / "sources_refresh.csv").open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(srows[0].keys()) if srows else ["source"])
            w.writeheader()
            for r in srows:
                w.writerow(r)
    st = M.build(out=HERE)
    import json
    meta = json.loads((HERE / "summary.json").read_text())
    meta["source"] = ("out/twin6/market6c/listings.csv and new.csv (issue 424's survey of 2026-11-27, refreshed on "
                      "2026-12-05: out/twin6/market6c/fold.py); twin/market6.py")
    (HERE / "summary.json").write_text(json.dumps(meta, indent=1, default=str) + "\n")
    print(f"{len(new_rows)} refresh rows: {len(added)} new listings, {refreshed} of the survey's seen again, "
          f"{sum(dropped.values())} left out {dict(dropped)}")
    by = Counter(r["station"] for r in added)
    print("new listings by station:", dict(sorted(by.items())))
    print("regions of the new:", dict(Counter(r["region"] or "?" for r in added)),
          "with a distance:", sum(1 for r in added if r["dist_km"] != ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
