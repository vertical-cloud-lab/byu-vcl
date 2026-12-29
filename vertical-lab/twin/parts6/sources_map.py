"""How threads 1 and 3's files set the parts (``sources.apply`` calls these; the commits read are in
``out/parts6/sources/sources.json``).

Thread 1, DAL ``market/part_volumes.csv`` (issue 570): one ``all (total)`` row per part. The twin takes its middle
case: units a year (``units_mid``), the printed part's price (``price_am_usd_mid``), the annual spend and, as the
value of time, ``value_per_month_earlier_usd_mid`` (thread 1's benefit a year over twelve: what one month sooner is
worth). Thread 1 counts each part's market family where the exact part is too small to count, and says so in
``unit_counted`` and ``scope``; the twin keeps those words.

Thread 3, DAL ``qualification/test_matrix.csv`` (issue 572): every row of a part becomes a step of its
qualification program (engine ``_qual_program``): gate, days low and high, dollars low and high, BYU or outside,
and ``depends_on``. Two numbers come out of the rows: how many powder lots G1 accepts (its ``powder lot`` row's
count; the twin makes them on its atomizer) and how many specimens the design values rest on (the first G3 row
whose test is tensile). The first article on FT-1 (the twin's own check before qualification) takes the first
inspection and the first functional test of the matrix's part-level sequence, at their low days and dollars.
"""
from __future__ import annotations


def _f(x, default=None):
    try:
        return float(str(x).replace(",", ""))
    except (TypeError, ValueError):
        return default


def apply_values(parts, rows):
    for pid, p in parts.items():
        tot = [r for r in rows if r.get("part_id") == pid and (r.get("role") or "").strip() == "total"]
        if not tot:
            continue
        r = tot[0]
        p.volume_per_yr = _f(r.get("units_mid"), p.volume_per_yr)
        p.price_usd = _f(r.get("price_am_usd_mid"), p.price_usd)
        p.extra.update(
            value_month_usd=_f(r.get("value_per_month_earlier_usd_mid")),
            annual_spend_usd=_f(r.get("annual_spend_usd_mid")),
            benefit_usd_per_yr=_f(r.get("benefit_usd_per_yr_mid")),
            units_band=(_f(r.get("units_low")), _f(r.get("units_mid")), _f(r.get("units_high"))),
            unit_counted=r.get("unit_counted", ""), market_scope=r.get("scope", ""),
            market_status=r.get("status", ""), qual_months_t1=(_f(r.get("qual_time_months_low")),
                                                                _f(r.get("qual_time_months_high"))))
        p.value_source = (f"thread 1, DAL market/part_volumes.csv ({r.get('scope', '')}: "
                          f"{r.get('unit_counted', '')}; {r.get('status', '')})")


def apply_gates(parts, rows):
    for pid, p in parts.items():
        rs = [r for r in rows if r.get("part_id") == pid]
        if not rs:
            continue
        prog = []
        for r in rs:
            prog.append(dict(id=r["row_id"], level=r.get("level", ""), kind=r.get("kind", ""),
                             gate=(r.get("gate") or "").strip(), seq=r.get("sequence", ""), test=r.get("test", ""),
                             spec=_f(r.get("specimens")), unit=r.get("specimens_unit", ""),
                             clo=_f(r.get("cost_low_usd"), 0.0), chi=_f(r.get("cost_high_usd"), 0.0),
                             dlo=_f(r.get("days_low"), 0.0), dhi=_f(r.get("days_high"), 0.0),
                             where=(r.get("byu_or_outside") or "outside").strip(),
                             deps=[d.strip() for d in (r.get("depends_on") or "").split(";") if d.strip()]))
        lots = [x for x in prog if x["gate"] == "G1" and "lot" in (x["unit"] or "")]
        n_lots = int(round(lots[0]["spec"])) if lots and lots[0]["spec"] else 1
        dv = [x for x in prog if x["gate"] == "G3" and "tensile" in x["test"].lower() and x["spec"]]
        part_tests = sorted([x for x in prog if x["gate"] == "G4" and x["seq"]], key=lambda x: _f(x["seq"], 99))
        # the FT-1 first article runs thread 3's first part-level inspection and its first functional test, at their
        # low case: one piece, the twin's own pre-qualification check
        insp = [x for x in part_tests if x["kind"].startswith("inspect")][:1]
        func = [x for x in part_tests if x["kind"] == "test"][:1]
        fa = insp + func or part_tests[:2]
        if fa:
            p.accept_usd = float(sum(x["clo"] for x in fa))
            p.accept_days = float(sum(x["dlo"] for x in fa))
            p.accept_tests = "; ".join(x["test"].split("(")[0].split(",")[0].strip() for x in fa) + \
                " (thread 3's first inspection and first test, low case)"
        p.extra.update(qual_rows=prog, q_lots=max(1, min(n_lots, 10)),     # P3's 10 lots (P3-M01); was capped at 5
                       dv_specimens=int(dv[0]["spec"]) if dv else 12,
                       qual_tests_t3="; ".join(x["test"].split("(")[0].split(",")[0].strip() for x in part_tests))
