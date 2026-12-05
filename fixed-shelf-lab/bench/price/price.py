#!/usr/bin/env python3
"""Price and installation-complexity benchmark: fixed shelves (issue 505) against the VLM lab and the flat lab.

    python3 price.py          # items.tsv -> results.json, tables.md, totals.png, install.png, README.md's tables
    python3 price.py check    # recompute the layout geometry from fixed-shelf-lab/layouts.py and compare

Standard library plus matplotlib. Every price is a line in items.tsv with its source; this script only multiplies
and adds. Low and high add every line's low or every line's high, so they are corners, not a confidence interval.
Ten years are undiscounted: capital + 10 x the yearly lines + the replacements due within ten years.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[1]                       # fixed-shelf-lab/
YEARS = 10
LEVELS = ("low", "mid", "high")

# ---------------------------------------------------------------------------------------------------- geometry
# From fixed-shelf-lab/layouts.py at e1c29d5 (Layout(kind).stats(), .lanes, .depth); `price.py check` recomputes.
# lane_m: guide-line length along the aisles; spur_m: the spurs from a lane into each bay; depth_m and span_m: the
# storage zone (back of the back row to the front of the front aisle, and the lanes' x extent, 3 m past each end).
GEOM = {
    #     pallets systems aisles lane_m  spur_m depth_m span_m  fixed_A portals travel_A travel_B
    "A":  (96,  2, 1, 25.898, 15.6, 4.919, 25.898, 2, 0, 0, 0),
    "A2": (384, 8, 4, 103.59, 62.4, 19.677, 25.898, 8, 0, 0, 0),
    "A3": (384, 8, 4, 103.59, 62.4, 19.677, 25.898, 0, 0, 4, 0),
    "B":  (96,  2, 1, 15.449, 24.0, 6.538, 15.449, 0, 1, 0, 0),
    "B2": (384, 8, 2, 51.796, 96.0, 13.227, 25.898, 0, 4, 0, 0),
    "B3": (384, 8, 2, 51.796, 96.0, 13.227, 25.898, 0, 0, 0, 2),
}
AISLE_W = {"A": 3.70, "B": 4.10}            # world.py AISLE_A, AISLE_B (pallet edge to pallet edge)
ROW_RAIL = 22.898                           # travelling frames' rails: ROW_LEN + 2 x 1.5 m (layouts.py)
# Driven axis metres per gantry, from world.py: Z belts 0.2-13.3 m; X beam SYS_L + 0.84 m (fixed) or 3.3 m
# (travelling); the portal's Y slide 1.7 m; a travelling frame's travel axis along its floor rail.
AXES = {
    "fixed_A": 10.29 + 2 * 13.1,                       # X beam, two Z columns
    "portal": 10.29 + 1.7 + 4 * 13.1,                  # X beam, Y slide, four Z columns
    "travel_A": ROW_RAIL + 2 * 12.9 + 3.3,             # travel, two Z columns, short X
    "travel_B": 2 * ROW_RAIL + 4 * 13.1 + 3.3 + 1.7,   # travel on both sides, four Z columns, short X, Y slide
}
MACHINES_M2 = 241.5        # PR 406's floor machines' block (12 machines, the 3.0 m MiR aisle, chargers), every lab
TRUCK_BAY_M2 = 20.0        # stand-in: the truck's parking and charging bay and a pallet staging spot

# The comparators (PR 318's lab as PR 406 and PR 410 have it). Four labs' worth for the 384-pallet layouts.
COMP = {
    "VLM": dict(labs=1, positions=45, area_m2=292.0),
    "VLMx4": dict(labs=4, positions=180, area_m2=4 * 292.0),
    "flat": dict(labs=1, positions=None, area_m2=398.0, bench_ft=28.98 * 3.281, bench_pos=31),
    "flat45": dict(labs=1, positions=45, area_m2=592.0, bench_ft=45 * 2.45 * 3.281, bench_pos=45),
    "flat45x4": dict(labs=4, positions=180, area_m2=4 * 592.0, bench_ft=4 * 45 * 2.45 * 3.281, bench_pos=180),
}

NAMES = {
    "A": "A: 96 pallets, 2 gantries", "B": "B: 96 pallets, 1 portal",
    "VLM": "VLM lab: 2 Shuttles, 45 trays", "flat45": "Flat: 45 bench positions",
    "flat": "Flat: today's 43 instruments",
    "A2": "A2: 384 pallets, 8 gantries", "A3": "A3: 384, 4 travelling frames",
    "B2": "B2: 384, 4 portals", "B3": "B3: 384, 2 travelling portals",
    "VLMx4": "VLM x4: 8 Shuttles, 180 trays", "flat45x4": "Flat x4: 180 bench positions",
}
FAMILY = {"A": "fixed_A", "A2": "fixed_A", "A3": "fixed_A", "B": "fixed_B", "B2": "fixed_B", "B3": "fixed_B",
          "VLM": "vlm", "VLMx4": "vlm", "flat": "flat", "flat45": "flat", "flat45x4": "flat"}
SCALE1 = ["A", "B", "VLM", "flat45", "flat"]
SCALE4 = ["A2", "A3", "B2", "B3", "VLMx4", "flat45x4"]
ORDER = SCALE1 + SCALE4
SCOPES = {
    "all": ORDER, "fixed": ["A", "A2", "A3", "B", "B2", "B3"], "fixed96": ["A", "B"],
    "fixed384": ["A2", "A3", "B2", "B3"], "vlm": ["VLM", "VLMx4"], "flat": ["flat", "flat45", "flat45x4"],
}
CATS = ["Storage", "Services to positions", "Robots", "Truck, guidance, floor works", "Safety, permits, training"]


def params(key: str) -> dict:
    """The quantities items.tsv's qty_rule expressions use."""
    p = dict(labs=1, pallets=0, systems=0, aisles=0, lane_m=0.0, spur_m=0.0, aisle_m2=0.0, zone_m2=0.0,
             gantries=0, z_columns=0, axis_m=0.0, ceil_rail_m=0.0, floor_rail_m=0.0, trucks=0, bench_ft=0.0,
             bench_pos=0,
             positions=None, area_m2=0.0)
    if key in GEOM:
        pal, sys_, ais, lane, spur, depth, span, fa, po, ta, tb = GEOM[key]
        labs = pal // 96
        zone = span * depth
        p.update(labs=labs, pallets=pal, systems=sys_, aisles=ais, lane_m=lane, spur_m=spur,
                 aisle_m2=lane * AISLE_W[key[0]], zone_m2=zone, gantries=fa + po + ta + tb,
                 z_columns=2 * fa + 4 * po + 2 * ta + 4 * tb,
                 axis_m=fa * AXES["fixed_A"] + po * AXES["portal"] + ta * AXES["travel_A"] + tb * AXES["travel_B"],
                 ceil_rail_m=(ta + 2 * tb) * ROW_RAIL, floor_rail_m=(ta + 2 * tb) * ROW_RAIL, trucks=1,
                 positions=pal // 2, area_m2=labs * MACHINES_M2 + zone + TRUCK_BAY_M2)
    else:
        p.update(COMP[key])
    return p


def category(item: str, kind: str) -> str:
    head = item.split(":")[0]
    if head == "floor":
        return "Floor"
    if head == "replacement":
        return "Replacements"
    if head == "staff":
        return "Staff hours"
    if kind == "yearly":
        return "Upkeep"
    if item.startswith(("vlm: CombiTac", "vlm: UPS", "pallet: utility")) or head == "services":
        return "Services to positions"
    if head in ("rack", "structure", "pallet", "vlm", "flat"):
        return "Storage"
    if head in ("common", "gantry"):
        return "Robots"
    if head in ("truck", "guidance", "floorworks"):
        return "Truck, guidance, floor works"
    return "Safety, permits, training"


def read_items() -> list[dict]:
    with open(HERE / "items.tsv", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    for r in rows:
        for k in ("unit_low", "unit_mid", "unit_high"):
            r[k] = float(r[k])
        assert r["kind"] in ("once", "yearly"), r["item"]
        assert r["unit_low"] <= r["unit_mid"] <= r["unit_high"], r["item"]
        r["layouts"] = sorted({k for s in r["layout_scope"].split(",") for k in SCOPES.get(s.strip(), [s.strip()])})
        assert all(k in ORDER for k in r["layouts"]), r["layout_scope"]
    return rows


def compute(rows: list[dict]) -> dict:
    out = {}
    for key in ORDER:
        p = params(key)
        env = {k: v for k, v in p.items() if v is not None}
        lines, tot = [], {}
        for r in rows:
            if key not in r["layouts"]:
                continue
            q = float(eval(r["qty_rule"], {"__builtins__": {}, "max": max, "min": min}, env))  # noqa: S307
            if q == 0:
                continue
            cat = category(r["item"], r["kind"])
            v = {lv: q * r[f"unit_{lv}"] for lv in LEVELS}
            lines.append(dict(item=r["item"], qty=round(q, 2), kind=r["kind"], category=cat, **v))
            for lv in LEVELS:
                tot.setdefault(cat, dict.fromkeys(LEVELS, 0.0))[lv] += v[lv]
        z = dict.fromkeys(LEVELS, 0.0)
        g = lambda c: tot.get(c, z)                                     # noqa: E731
        capital = {lv: sum(g(c)[lv] for c in CATS) for lv in LEVELS}
        upkeep = {lv: g("Upkeep")[lv] for lv in LEVELS}
        floor = {lv: g("Floor")[lv] for lv in LEVELS}
        repl = {lv: g("Replacements")[lv] for lv in LEVELS}
        staff = {lv: g("Staff hours")[lv] for lv in LEVELS}            # the safety review's staff time: apart
        ten = {lv: capital[lv] + YEARS * (upkeep[lv] + floor[lv]) + repl[lv] for lv in LEVELS}
        pos = p["positions"]
        out[key] = dict(
            name=NAMES[key], family=FAMILY[key], labs=p["labs"], positions_tray_equivalent=pos,
            pallets=p["pallets"] or None, area_m2=round(p["area_m2"], 1), zone_m2=round(p["zone_m2"], 1) or None,
            capital=capital, yearly_cash=upkeep, yearly_floor=floor, replacements=repl, ten_year=ten,
            yearly_staff_not_in_totals=staff,
            ten_year_upkeep=YEARS * upkeep["mid"] + repl["mid"], ten_year_floor=YEARS * floor["mid"],
            capital_per_position={lv: capital[lv] / pos for lv in LEVELS} if pos else None,
            ten_year_per_position={lv: ten[lv] / pos for lv in LEVELS} if pos else None,
            by_category={c: tot[c] for c in tot}, lines=lines,
            params={k: (round(v, 2) if isinstance(v, float) else v) for k, v in p.items()})
    return out


# ---------------------------------------------------------------------------------------------- complexity
CRITERIA = [
    ("trades", "Trades", "0: 3 or fewer; 1: 4-6; 2: 7-9; 3: 10 or more"),
    ("permits", "Permits", "one point each, at most 3: stamped rack calcs with special inspection; high-piled storage "
                           "or a sprinkler redesign; a structural review of attachments to the building; the truck "
                           "maker's written approval of a modification; fire-marshal questions on a non-standard machine"),
    ("lead", "Lead time", "0: under 8 weeks; 1: 8-16; 2: 16-26; 3: over 26, or a custom build with no lead time found"),
    ("install", "On site", "0: under 2 weeks; 1: 2-6; 2: 6-12; 3: over 12"),
    ("floor", "Floor works", "0: none; 1: anchors or a slab check; 2: plus saw-cut guidewire and a survey; 3: plus "
                             "grinding, embedded rails or slab reinforcement"),
    ("building", "Building", "0: 18 ft clear or less; 1: up to 28 ft; 2: up to 36 ft (a few buildings near Provo); "
                             "3: over 36 ft (none listed near BYU)"),
    ("custom", "Custom parts", "custom-engineered systems with no catalogue product, one point each, at most 3"),
    ("units", "Robot builds", "custom robot units to build and commission: 0: none; 1: 1-2; 2: 3-5; 3: 6 or more"),
    ("teach", "Positions", "positions to teach and verify: 0: 10 or fewer; 1: 11-50; 2: 51-150; 3: over 150"),
]
_FIX = dict(trades=3, permits=3, lead=3, floor=3, building=3, custom=3)
SCORES = {
    "flat": dict(trades=1, permits=0, lead=1, install=1, floor=0, building=0, custom=0, units=0, teach=1),
    "flat45": dict(trades=1, permits=0, lead=1, install=1, floor=0, building=0, custom=0, units=0, teach=1),
    "flat45x4": dict(trades=1, permits=0, lead=1, install=2, floor=0, building=0, custom=0, units=0, teach=3),
    "VLM": dict(trades=2, permits=2, lead=2, install=1, floor=1, building=2, custom=2, units=0, teach=1),
    "VLMx4": dict(trades=2, permits=2, lead=2, install=2, floor=1, building=2, custom=2, units=0, teach=2),
    "A": dict(_FIX, install=2, units=1, teach=2),
    "B": dict(_FIX, install=2, units=1, teach=2),
    "A2": dict(_FIX, install=3, units=3, teach=3),
    "A3": dict(_FIX, install=3, units=2, teach=3),
    "B2": dict(_FIX, install=3, units=2, teach=3),
    "B3": dict(_FIX, install=3, units=1, teach=3),
}


def money(x: float) -> str:
    if abs(x) >= 1e6:
        return f"${x / 1e6:.2f}M"
    return f"${x / 1e3:,.0f}k"


def delta(x: float) -> str:
    return "-" if abs(x) < 1 else ("+" if x > 0 else "−") + money(abs(x))


def rng(d: dict) -> str:
    return f"{money(d['mid'])} ({money(d['low'])}-{money(d['high'])})"


# -------------------------------------------------------------------------------------------------- tables
def tables(res: dict) -> dict:
    t = {}
    head = ("| Layout | Positions (tray equiv.) | Floor (m²) | Capital | Yearly cash, without floor | Floor a year "
            "(mid) | Ten years | Ten years against the VLM (mid) | Capital per position | Ten years per position |\n"
            "|---|---|---|---|---|---|---|---|---|---|\n")
    body = ""
    for scale, keys in (("**Lab scale** (96 pallets ≈ the twin's lab)", SCALE1),
                        ("**Four labs** (384 pallets)", SCALE4)):
        body += f"| {scale} | | | | | | | | | |\n"
        ref = res["VLM" if keys is SCALE1 else "VLMx4"]["ten_year"]["mid"]
        for k in keys:
            r = res[k]
            pos = r["positions_tray_equivalent"]
            cpp = money(r["capital_per_position"]["mid"]) if pos else "-"
            tpp = money(r["ten_year_per_position"]["mid"]) if pos else "-"
            body += (f"| {r['name']} | {pos if pos else '-'} | {r['area_m2']:,.0f} | {rng(r['capital'])} | "
                     f"{rng(r['yearly_cash'])} | {money(r['yearly_floor']['mid'])} | {rng(r['ten_year'])} | "
                     f"{delta(r['ten_year']['mid'] - ref)} | {cpp} | {tpp} |\n")
    t["headline"] = head + body

    cats = CATS + ["Upkeep", "Floor", "Replacements", "Staff hours"]
    lab = {"Upkeep": "Upkeep a year", "Floor": "Floor a year", "Staff hours": "Safety staff time a year (not in totals)"}
    h = "| Layout | " + " | ".join(lab.get(c, c) for c in cats) + " |\n"
    h += "|---" * (len(cats) + 1) + "|\n"
    for k in ORDER:
        bc = res[k]["by_category"]
        h += f"| {res[k]['name']} | " + " | ".join(money(bc[c]["mid"]) if c in bc else "-" for c in cats) + " |\n"
    t["categories"] = h

    order = sorted(ORDER, key=lambda k: (sum(SCORES[k].values()), ORDER.index(k)))
    h = "| Layout | " + " | ".join(c[1] for c in CRITERIA) + " | Total (of 27) |\n" + "|---" * (len(CRITERIA) + 2) + "|\n"
    for k in order:
        s = SCORES[k]
        h += f"| {NAMES[k]} | " + " | ".join(str(s[c[0]]) for c in CRITERIA) + f" | **{sum(s.values())}** |\n"
    t["install"] = h
    t["rubric"] = "\n".join(f"- **{c[1]}**: {c[2]}." for c in CRITERIA)
    return t


def write_tables_md(res: dict, t: dict) -> None:
    md = ["# Price benchmark tables", "",
          "Written by `price.py` from `items.tsv`; do not edit by hand. Mid values, with low-high in brackets where "
          "given. Low and high add every line's low or high. Undiscounted 2026 USD.", "",
          "## Headline", "", t["headline"], "## Capital by category, and yearly lines (mid)", "", t["categories"],
          "## Installation complexity", "", t["install"], t["rubric"], "", "## Every line, per layout (mid)", ""]
    for k in ORDER:
        r = res[k]
        md += [f"### {r['name']}", "", f"Floor {r['area_m2']:,.0f} m²; capital {rng(r['capital'])}; ten years "
               f"{rng(r['ten_year'])}.", "", "| Item | Qty | Kind | Low | Mid | High |", "|---|---|---|---|---|---|"]
        for ln in r["lines"]:
            md.append(f"| {ln['item']} | {ln['qty']:,g} | {ln['kind']} | {ln['low']:,.0f} | {ln['mid']:,.0f} | "
                      f"{ln['high']:,.0f} |")
        md.append("")
    (HERE / "tables.md").write_text("\n".join(md))


def update_readme(t: dict) -> None:
    path = HERE / "README.md"
    if not path.exists():
        return
    text = path.read_text()
    for tag in ("headline", "categories", "install", "rubric"):
        pat = re.compile(rf"(<!-- price.py:{tag} -->\n).*?(<!-- /price.py:{tag} -->)", re.S)
        text = pat.sub(lambda m: m.group(1) + t[tag].rstrip("\n") + "\n" + m.group(2), text)
    path.write_text(text)


# -------------------------------------------------------------------------------------------------- figures
COL = {"fixed_A": "#257de0", "fixed_B": "#00a383", "vlm": "#f47230", "flat": "#7d7d7d"}
INK, INK2, GRID, BG = "#1f1f1f", "#666666", "#e6e6e6", "#ffffff"


def esc(s: str) -> str:
    """Keep matplotlib from reading a pair of dollar signs as mathtext."""
    return s.replace("$", r"\$")


def tint(hexc: str, f: float) -> tuple:
    h = hexc.lstrip("#")
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c + (1 - c) * (1 - f) for c in rgb)


def fig_totals(res: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch

    fig, axes = plt.subplots(2, 1, figsize=(11.5, 8.2), gridspec_kw=dict(height_ratios=[len(SCALE1), len(SCALE4)]),
                             facecolor=BG)
    titles = ["Lab scale: 96 pallets, about the twin's lab (45 trays)", "Four labs: 384 pallets (180-192 trays)"]
    for ax, keys, title in zip(axes, (SCALE1, SCALE4), titles):
        ax.set_facecolor(BG)
        ys = list(range(len(keys)))[::-1]
        xmax = max(res[k]["ten_year"]["high"] for k in keys)
        for y, k in zip(ys, keys):
            r, c = res[k], COL[res[k]["family"]]
            segs = [r["capital"]["mid"], r["ten_year_upkeep"], r["ten_year_floor"]]
            left = 0.0
            for v, f in zip(segs, (1.0, 0.55, 0.25)):
                ax.barh(y, v, left=left, height=0.62, color=tint(c, f), edgecolor=BG, linewidth=1.5)
                left += v
            lo, hi = r["ten_year"]["low"], r["ten_year"]["high"]
            ax.plot([lo, hi], [y, y], color=INK, lw=1.1, zorder=3)
            for xx in (lo, hi):
                ax.plot([xx, xx], [y - 0.14, y + 0.14], color=INK, lw=1.1, zorder=3)
            ax.text(hi + xmax * 0.012, y, esc(f"{money(r['ten_year']['mid'])}  ({money(lo)}-{money(hi)})"),
                    va="center", ha="left", fontsize=9.5, color=INK)
        ax.set_yticks(ys, [NAMES[k] for k in keys], fontsize=10, color=INK)
        ax.set_xlim(0, xmax * 1.32)
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: esc(f"${v / 1e6:.0f}M") if v else "0"))
        ax.tick_params(axis="x", colors=INK2, labelsize=9)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.set_title(title, loc="left", fontsize=11, color=INK, pad=6)
    handles = [Patch(facecolor=tint("#555555", f), edgecolor="none", label=lab) for f, lab in
               ((1.0, "capital"), (0.55, "ten years of upkeep and replacements"), (0.25, "ten years of floor"))]
    handles.append(plt.Line2D([], [], color=INK, lw=1.1, label="low-high range of the ten-year total"))
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, fontsize=9.5, bbox_to_anchor=(0.5, 0.0))
    fig.suptitle("Ten-year cost of each layout (mid), undiscounted 2026 USD", x=0.01, ha="left", fontsize=13,
                 color=INK, y=0.995)
    fig.text(0.01, 0.958, esc("Colour: fixed racks, A family (blue) and B family (green); VLM (orange); flat benches (grey). "
             "Floor at the twin's $437/m² a year. Prices from items.tsv; many are stand-ins."), fontsize=9, color=INK2)
    fig.text(0.01, 0.938, esc("In every bar, per lab: two mobile manipulators (about $0.54M over ten years) and the floor "
             "machines' 241.5 m² (about $1.06M over ten years)."), fontsize=9, color=INK2)
    fig.tight_layout(rect=(0, 0.05, 1, 0.93))
    fig.savefig(HERE / "totals.png", dpi=150, facecolor=BG)
    plt.close(fig)


def fig_install() -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    order = sorted(ORDER, key=lambda k: (sum(SCORES[k].values()), ORDER.index(k)))
    cols = [c[1].replace(" ", "\n") for c in CRITERIA]
    fig, ax = plt.subplots(figsize=(11.5, 5.6), facecolor=BG)
    ax.set_facecolor(BG)
    ramp = ["#eef4fc", "#bcd6f5", "#6aa5ea", "#1f5fae"]          # one hue, light to dark: scores 0-3
    for i, k in enumerate(order):
        y = len(order) - 1 - i
        for j, c in enumerate(CRITERIA):
            s = SCORES[k][c[0]]
            ax.add_patch(plt.Rectangle((j, y), 0.94, 0.86, color=ramp[s], lw=0))
            ax.text(j + 0.47, y + 0.43, str(s), ha="center", va="center", fontsize=10,
                    color=BG if s >= 3 else INK)
        tot = sum(SCORES[k].values())
        x0 = len(CRITERIA) + 0.25
        ax.add_patch(plt.Rectangle((x0, y + 0.18), 2.6 * tot / 27, 0.5, color=tint(COL[FAMILY[k]], 1.0), lw=0))
        ax.text(x0 + 2.6 * tot / 27 + 0.08, y + 0.43, f"{tot}", va="center", fontsize=10, color=INK)
    ax.set_xlim(0, len(CRITERIA) + 3.3)
    ax.set_ylim(-0.1, len(order))
    ax.set_xticks([j + 0.47 for j in range(len(CRITERIA))] + [len(CRITERIA) + 1.5], cols + ["Total\nof 27"],
                  fontsize=9.5, color=INK)
    ax.xaxis.tick_top()
    ax.set_yticks([len(order) - 1 - i + 0.43 for i in range(len(order))], [NAMES[k] for k in order], fontsize=10,
                  color=INK)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.suptitle("Installation complexity: each criterion 0 (easy) to 3 (hard); rubric in the README", x=0.01,
                 ha="left", fontsize=12.5, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(HERE / "install.png", dpi=150, facecolor=BG)
    plt.close(fig)


# ---------------------------------------------------------------------------------------------------- check
def check() -> None:
    """Recompute GEOM from layouts.py (imports pyvista through geom.py)."""
    sys.path.insert(0, str(LAB))
    import layouts as L          # noqa: E402
    import world as W            # noqa: E402
    ok = True
    for k, g in GEOM.items():
        lay = L.Layout(k)
        st = lay.stats()
        lane = sum(x1 - x0 for (_, x0, x1, _, _) in lay.lanes)
        spur = sum(abs(ln - fy) for (ln, _, _, xs, faces) in lay.lanes for _ in xs for fy in faces)
        span = max(x1 for (_, _, x1, _, _) in lay.lanes) - min(x0 for (_, x0, _, _, _) in lay.lanes)
        got = (st["pallets"], len(lay.systems), st["aisles"], round(lane, 2), round(spur, 1), round(lay.depth, 3),
               round(span, 3), len(lay.fixed_A), len(lay.portals), len(lay.travel_A), len(lay.travel_B))
        want = tuple(round(v, 3) if isinstance(v, float) else v for v in g)
        same = all(abs(a - b) < 0.02 for a, b in zip(got, want))
        ok &= same
        print(k, "ok" if same else f"MISMATCH got {got} want {want}")
    print("aisles", W.AISLE_A, W.AISLE_B, "->", AISLE_W, "| ROW_LEN + 3", round(L.ROW_LEN + 3.0, 3), "->", ROW_RAIL)
    sys.exit(0 if ok else 1)


def check_controls(rows: list[dict]) -> None:
    """Warn if items.tsv's copies of the safety review's controls have drifted from controls.tsv."""
    path = LAB / "safety" / "controls.tsv"
    if not path.exists():
        return
    with open(path, newline="") as f:
        ctrl = {r["item"]: r for r in csv.DictReader(f, delimiter="\t")}
    for r in rows:
        if not r["source"].startswith("fixed-shelf-lab/safety/controls.tsv"):
            continue
        c = ctrl.get(r["item"].split(": ", 1)[1])
        if c is None:
            print("WARNING: no longer in controls.tsv:", r["item"][:80])
            continue
        lo = 0.0 if "Conditional" in r["note"] else float(c["unit_low_usd"])
        if (abs(r["unit_low"] - lo) > 0.01 or abs(r["unit_high"] - float(c["unit_high_usd"])) > 0.01
                or c["kind"].strip() != r["kind"]):
            print("WARNING: controls.tsv changed:", r["item"][:80])
    if len(ctrl) != 53:
        print(f"NOTE: controls.tsv has {len(ctrl)} rows; items.tsv was built from 53")


def main() -> None:
    if sys.argv[1:] == ["check"]:
        check()
    rows = read_items()
    check_controls(rows)
    res = compute(rows)
    t = tables(res)
    meta = dict(note="price.py from items.tsv; USD 2026, undiscounted; low/high add every line's low/high",
                years=YEARS, machines_m2=MACHINES_M2, truck_bay_m2=TRUCK_BAY_M2, axes_m_per_gantry=AXES,
                install_scores=SCORES, install_criteria={c[0]: c[2] for c in CRITERIA})
    (HERE / "results.json").write_text(json.dumps(dict(meta=meta, layouts=res), indent=1))
    write_tables_md(res, t)
    update_readme(t)
    fig_totals(res)
    fig_install()
    for k in ORDER:
        r = res[k]
        print(f"{k:9s} capital {rng(r['capital']):34s} yearly {rng(r['yearly_cash']):30s} "
              f"floor/yr {money(r['yearly_floor']['mid']):8s} ten {rng(r['ten_year'])}  area {r['area_m2']:.0f}")


if __name__ == "__main__":
    main()
