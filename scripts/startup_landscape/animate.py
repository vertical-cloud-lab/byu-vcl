#!/usr/bin/env python3
"""Animated readout of the startup survey: GIFs for the PR, and a narrated video.

    python scripts/startup_landscape/animate.py facts   # the numbers the charts and narration use, checked against the data
    python scripts/startup_landscape/animate.py gifs    # docs/startup-landscape/figures/anim/*.gif
    python scripts/startup_landscape/animate.py tts     # speak the narration (Kokoro v1.0) into $SL_VIDEO_DIR/narration
    python scripts/startup_landscape/animate.py video   # $SL_VIDEO_DIR/startup_landscape_readout.mp4, .srt and a contact sheet

Everything drawn comes from docs/startup-landscape/data/ through analyze.load() and
job_postings.jsonl. The narration (NARRATION below) quotes numbers; facts() computes each
one from the data and check_facts() fails if a quoted number no longer matches, so the
script cannot say something the data stopped saying.

The voice is the one the lab's other videos use: Kokoro v1.0 (open weights), stock voice
af_heart at 0.96 speed, through kokoro-onnx. The model files are not in the repo:

    mkdir -p /tmp/kokoro && cd /tmp/kokoro
    curl -fLO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
    curl -fLO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
    pip install kokoro-onnx soundfile scipy matplotlib numpy   # and ffmpeg on PATH
"""
import calendar
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import date

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze as A  # noqa: E402  (sets the Agg backend and the survey's chart style)

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter, MaxNLocator  # noqa: E402

DOCS = A.OUT
GIF_DIR = os.path.join(DOCS, "figures", "anim")
VID_DOCS = os.path.join(DOCS, "video")
WORK = os.environ.get("SL_VIDEO_DIR", "/tmp/sl_video")
W_IN, H_IN = 12.8, 7.2          # every scene is drawn on this canvas; dpi sets the pixel size
GIF_DPI, GIF_FPS = 75, 12.5     # 960 x 540
VID_DPI, VID_FPS = 150, 25      # 1920 x 1080
BLUE, ORANGE, AQUA = A.SLOTS
SURFACE, INK, INK2, MUTED, GRID, AXIS = A.SURFACE, A.INK, A.INK2, A.MUTED, A.GRID, A.AXIS
FUNC_LABEL = {"ml-research": "ML research", "materials-science": "Materials science",
              "lab-automation": "Lab automation", "software-eng": "Software",
              "business-ops": "Business and operations", "leadership": "Leadership"}
END = 2026 + 331 / 365.0        # 28 Nov 2026, the survey's refresh date, as a decimal year

plt.rcParams.update({"font.size": 12, "axes.titlesize": 14, "axes.titleweight": "bold",
                     "axes.linewidth": 0.8, "grid.linewidth": 0.7})


# ------------------------------------------------------------------------------------ helpers
def yr(d):
    return d.year + (d.timetuple().tm_yday - 1) / (366.0 if calendar.isleap(d.year) else 365.0)


def esc(s):
    """Matplotlib reads a pair of dollar signs as mathtext; every string drawn goes through here."""
    return str(s).replace("$", r"\$")


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def fade(c, start, dur):
    return ease((c - start) / dur) if dur > 0 else float(c >= start)


def ftext(fig, x, y, s, **kw):
    kw.setdefault("color", INK)
    return fig.text(x, y, esc(s), **kw)


def atext(ax, x, y, s, **kw):
    kw.setdefault("color", INK)
    return ax.text(x, y, esc(s), **kw)


def chrome(fig, title, subtitle, source):
    ftext(fig, 0.045, 0.928, title, fontsize=24, fontweight="bold", va="center")
    ftext(fig, 0.045, 0.868, subtitle, fontsize=13.5, color=INK2, va="center")
    ftext(fig, 0.045, 0.032, source, fontsize=10.5, color=MUTED, va="center")


def legend_row(fig, items, y=0.812, x=0.047, line=False):
    """A legend as one row of swatches under the subtitle: always present for two or more series."""
    r = fig.canvas.get_renderer()
    for col, label in items:
        if line:
            fig.add_artist(plt.Line2D([x, x + 0.022], [y, y], color=col, lw=2.4, solid_capstyle="round",
                                      transform=fig.transFigure))
            x += 0.029
        else:
            fig.add_artist(plt.Rectangle((x, y - 0.011), 0.013, 0.022, color=col, transform=fig.transFigure, lw=0))
            x += 0.019
        t = ftext(fig, x, y, label, fontsize=12, color=INK2, va="center")
        x += t.get_window_extent(r).width / fig.bbox.width + 0.022


def style_axes(ax, ygrid=True, xgrid=False):
    ax.grid(axis="y", visible=ygrid)
    ax.grid(axis="x", visible=xgrid)
    ax.tick_params(length=0, labelsize=11.5, colors=MUTED, pad=7)
    ax.set_axisbelow(True)


def spread(ys, sep):
    """Label positions at least `sep` apart, each as near its own value as the others allow."""
    order = sorted(range(len(ys)), key=lambda i: ys[i])
    out = list(ys)
    for a, b in zip(order, order[1:]):
        if out[b] - out[a] < sep:
            out[b] = out[a] + sep
    return out


# ------------------------------------------------------------------------------------ data
def postings():
    with open(os.path.join(DOCS, "data", "job_postings.jsonl")) as fh:
        return [json.loads(line) for line in fh]


def equity(co):
    return [f for f in co["_funding"] if (f.get("type") or "equity") in A.CAPITAL]


def prep_funding(cos):
    """Per company: cumulative equity steps (decimal year, cumulative $M, round $M) and its era."""
    out = []
    for co in cos:
        eq = equity(co)
        steps, tot = [], 0.0
        for f in eq:
            if f.get("amount_usd_m"):
                tot += f["amount_usd_m"]
                steps.append((yr(f["_d"]), tot, f["amount_usd_m"]))
        if steps:
            out.append({"slug": co["slug"], "name": co["_name"], "new": eq[0]["_d"].year >= 2024,
                        "steps": steps, "total": tot, "rounds": len(steps)})
    return out


TEAM = ["lila-sciences", "periodic-labs", "cuspai", "medra",            # first round in 2024 or later
        "chemify", "citrine-informatics", "mitra-chem", "aionics"]     # first round before 2024


def prep_team(cos):
    """LinkedIn member counts (archived company pages) and equity rounds for the eight panels."""
    by = {c["slug"]: c for c in cos}
    out = []
    for slug in TEAM:
        co = by[slug]
        pts = [(yr(h["_d"]), h["value"], h["_d"]) for h in co["_headcount"]
               if h.get("method") == "linkedin-band" and h.get("value") is not None]
        rounds = []
        for f in equity(co):
            if not f.get("amount_usd_m") or yr(f["_d"]) < 2023.5:
                continue
            amt = f"${f['amount_usd_m']:.0f}M" if f["amount_usd_m"] >= 10 else f"${f['amount_usd_m']:g}M"
            m = re.match(r"(?i)\s*(pre-seed|seed|series ([a-d]))\b(?! ext)", f.get("round") or "")
            lab = amt + (" " + (m.group(2) or m.group(1).lower()) if m else "")
            if rounds and yr(f["_d"]) - rounds[-1][0] < 60 / 365.0:      # two closes within two months share a label
                rounds[-1] = (rounds[-1][0], rounds[-1][1] + "+" + amt)
            else:
                rounds.append((yr(f["_d"]), lab))
        out.append({"slug": slug, "name": co["_name"], "new": equity(co)[0]["_d"].year >= 2024,
                    "pts": pts, "rounds": rounds, "of": linkedin_series(cos)})
    return out


def linkedin_series(cos):
    """How many companies have a LinkedIn member count at two or more dates."""
    return sum(1 for co in cos if sum(1 for h in co["_headcount"] if h.get("method") == "linkedin-band"
                                      and h.get("value") is not None) >= 2)


QUARTERS = [f"{y}Q{q}" for y in range(2023, 2027) for q in range(1, 5)]


def quarter(d):
    return f"{d[:4]}Q{(int(d[5:7]) - 1) // 3 + 1}"


def prep_postings(rows, f=None):
    """New postings per quarter by function. DP Technology is left out: its board lists only roles
    still open (publish dates 2022-26), so its history is not comparable with the captured boards.
    f: facts(), for the numbers the callouts quote."""
    counts = {q: Counter() for q in QUARTERS}
    by_co = {q: Counter() for q in QUARTERS}
    earlier = 0
    for r in rows:
        if r["company"] == "dp-technology" or r["function"] not in A.FUNCTIONS:
            continue
        q = quarter(r["first_seen"])
        if q in counts:
            counts[q][r["function"]] += 1
            by_co[q][r["company"]] += 1
        else:
            earlier += 1
    return counts, by_co, earlier, f


PAY_ROWS = [  # (company, exact title, first seen, group, label); groups: 0 operators and technicians, 1 engineers, 2 scientists
    ("emerald-cloud-lab", "Laboratory Operator I, II, & III", "2024-05-06", 0, "Emerald Cloud Lab · Laboratory operator I–III"),
    ("emerald-cloud-lab", "Laboratory Operations Shift Manager", "2024-01-04", 0, "Emerald Cloud Lab · Lab operations shift manager"),
    ("radical-ai", "Automation Technician", "2026-08-21", 0, "Radical AI · Automation technician"),
    ("lila-sciences", "Lab Operations Specialist", "2026-09-28", 0, "Lila Sciences · Lab operations specialist"),
    ("lila-sciences", "Engineer I, Research Operations, (1st shift)", "2026-09-30", 0, "Lila Sciences · Engineer I, research operations"),
    ("radical-ai", "Laboratory Technician", "2026-11-12", 0, "Radical AI · Laboratory technician"),
    ("periodic-labs", "Laboratory Technician", "2026-07-16", 0, "Periodic Labs · Laboratory technician (contract)"),
    ("radical-ai", "Mechatronics Engineer", "2024-08-22", 1, "Radical AI · Mechatronics engineer"),
    ("radical-ai", "Materials Scientist – Thin Film Deposition", "2026-11-12", 2, "Radical AI · Materials scientist, thin films"),
    ("radical-ai", "Robotics Engineer", "2026-10-23", 1, "Radical AI · Robotics engineer"),
    ("periodic-labs", "Automation Engineer", "2025-09-22", 1, "Periodic Labs · Automation engineer"),
    ("radical-ai", "ML Research Engineer", "2026-09-17", 2, "Radical AI · ML research engineer"),
    ("periodic-labs", "Research Scientist, Thin Films", "2025-10-31", 2, "Periodic Labs · Research scientist, thin films"),
]
PAY_GROUPS = ["Operators and technicians", "Lab and automation engineers", "Research scientists and ML"]
HOURS = 2080  # a full-time year, for showing an hourly rate on the annual axis


def prep_pay(rows):
    """Posted base-pay ranges for lab roles, in $K a year; hourly rates at 2,080 hours."""
    idx = {(r["company"], r["title"], r["first_seen"]): r for r in rows}
    out = []
    for slug, title, seen, group, label in PAY_ROWS:
        r = idx[(slug, title, seen)]
        sal = r.get("salary")
        hourly = None
        if sal and sal.get("min"):
            lo, hi = sal["min"] / 1000.0, (sal.get("max") or sal["min"]) / 1000.0
            said = f"${round(lo, 1):g}–{round(hi, 1):g}K"
        else:
            m = re.search(r"\$\s*(\d+(?:\.\d+)?)\s*[-–]\s*\$\s*(\d+(?:\.\d+)?)\s*(?:/\s*hr|per hour)",
                          (r.get("pay_text") or "") + " " + (r.get("text") or ""))
            hourly = (float(m.group(1)), float(m.group(2)))
            lo, hi = hourly[0] * HOURS / 1000.0, hourly[1] * HOURS / 1000.0
            said = f"${hourly[0]:g}–{hourly[1]:g} an hour"
        out.append({"label": label, "lo": lo, "hi": hi, "said": said, "group": group, "hourly": hourly,
                    "year": seen[:4], "open": bool(r.get("open_now")), "slug": slug, "title": title})
    return sorted(out, key=lambda p: (p["lo"] + p["hi"]) / 2)


# The Emerald Cloud Lab team page lists people by department. Counts per capture, from
# docs/startup-landscape/companies/emerald-cloud-lab.md ("Laboratory Operations shrank across the move").
ECL_LAB_OPS = [("2020-09-19", 40), ("2021-12-07", 33), ("2022-12-09", 23), ("2023-07-20", 8), ("2026-10-09", 6)]


def facts(cos=None, rows=None):
    """Every number the narration and the cards quote, computed from the data."""
    cos = cos or A.load()
    rows = rows or postings()
    by = {c["slug"]: c for c in cos}
    fund = {s["slug"]: s for s in prep_funding(cos)}
    f = {"companies": len(cos), "postings": len(rows),
         "postings_with_text": sum(1 for r in rows if r.get("has_description")),
         "funded_since_2024": sum(1 for s in fund.values() if s["new"]),
         "funded_before_2024": sum(1 for s in fund.values() if not s["new"])}
    for slug in ("citrine-informatics", "emerald-cloud-lab", "periodic-labs", "lila-sciences", "cuspai"):
        f[f"raised_{slug}"] = round(fund[slug]["total"], 1)
    f["citrine_rounds"] = fund["citrine-informatics"]["rounds"]
    f["largest_round_before_2024"] = max(a for s in fund.values() for x, _, a in s["steps"] if x < 2024)
    lila = [x for x in equity(by["lila-sciences"]) if x.get("amount_usd_m")]
    f["lila_months"] = round((lila[-1]["_d"] - lila[0]["_d"]).days / 30.44)
    f["cuspai_series_b"] = max(x["amount_usd_m"] for x in equity(by["cuspai"]) if x.get("amount_usd_m"))

    def li(slug):
        return [(h["_d"], int(h["value"])) for h in by[slug]["_headcount"]
                if h.get("method") == "linkedin-band" and h.get("value") is not None]
    for slug in TEAM:
        s = li(slug)
        f[f"li_{slug}"] = [s[0][1], max(v for _, v in s), s[-1][1]]       # first, peak, latest
        f[f"li_{slug}_dates"] = [str(s[0][0]), str(s[-1][0])]
    per = li("periodic-labs")
    seed = equity(by["periodic-labs"])[0]["_d"]
    f["periodic_seed"] = str(seed)
    f["periodic_first_days_after_seed"] = (per[0][0] - seed).days
    f["periodic_after_3_months"] = [v for d, v in per if 80 <= (d - seed).days <= 110][-1]
    lil = li("lila-sciences")
    f["lila_li_months"] = round((lil[-1][0] - lil[0][0]).days / 30.44)

    def within(slug, lo_days, hi_days):
        s = li(slug)
        return max(s[-1][1] / v for d, v in s if lo_days <= (s[-1][0] - d).days <= hi_days)
    f["medra_growth_in_a_year"] = round(within("medra", 200, 366), 2)
    f["cuspai_growth_in_a_year"] = round(within("cuspai", 200, 366), 2)

    counts, by_co, earlier, _ = prep_postings(rows)
    recent = [q for q in QUARTERS if q >= "2025Q4"]
    f["postings_per_quarter_since_2025Q4"] = [sum(counts[q].values()) for q in recent]
    f["lila_share_since_2025Q4"] = round(sum(by_co[q]["lila-sciences"] for q in recent)
                                         / sum(sum(counts[q].values()) for q in recent), 3)
    first = [r for r in rows if r["company"] == "periodic-labs" and r["first_seen"] < str(seed)
             and r["function"] in A.FUNCTIONS and (seed - date.fromisoformat(r["first_seen"])).days <= 14]
    f["periodic_first_roles"] = len(first)
    f["periodic_first_roles_lab"] = sum(1 for r in first if r["function"] == "lab-automation")
    f["periodic_first_roles_seen"] = [min(r["first_seen"] for r in first), max(r["first_seen"] for r in first)]
    b = max(x["_d"] for x in equity(by["cuspai"]) if x.get("amount_usd_m"))
    after = [r for r in rows if r["company"] == "cuspai" and r["first_seen"] > str(b) and r["function"] in A.FUNCTIONS]
    f["cuspai_roles_since_series_b"] = len(after)
    f["cuspai_business_roles_since_series_b"] = sum(1 for r in after if r["function"] == "business-ops")
    for p in prep_pay(rows):
        f["pay_" + p["slug"] + "_" + re.sub(r"\W+", "_", p["title"]).strip("_").lower()] = (
            list(p["hourly"]) if p["hourly"] else [p["lo"], p["hi"]])
    ecl = [r for r in rows if r["company"] == "emerald-cloud-lab" and "Pittsburgh" in str(r.get("location"))]
    f["ecl_pittsburgh_roles_2024"] = sorted(r["title"] for r in ecl if r["first_seen"].startswith("2024"))
    so = next(r for r in ecl if r["title"] == "Scientific Operations")
    f["pay_ecl_scientific_operations"] = [so["salary"]["min"] / 1000.0, so["salary"]["max"] / 1000.0]
    f["periodic_gain_first_3_months"] = f["periodic_after_3_months"] - per[0][1]
    f["periodic_gain_after_that"] = per[-1][1] - f["periodic_after_3_months"]
    f["periodic_months_after_that"] = round((per[-1][0] - [d for d, v in per if 80 <= (d - seed).days <= 110][-1]).days / 30.44)
    tp = [(h["_d"], int(h["value"])) for h in by["emerald-cloud-lab"]["_headcount"]
          if h.get("method") == "team-page" and h.get("value") is not None]
    f["ecl_team_page"] = [v for _, v in tp]
    f["ecl_team_page_years"] = round((tp[-1][0] - tp[0][0]).days / 365.25, 1)
    f["ecl_lab_ops"] = [v for _, v in ECL_LAB_OPS]
    return f


EXPECT = {  # what the narration says; check_facts() compares each with facts()
    "companies": 25, "postings": 974, "citrine_rounds": 6, "raised_citrine-informatics": 65.7,
    "raised_emerald-cloud-lab": 98.1, "largest_round_before_2024": 97, "raised_periodic-labs": 300.0,
    "raised_lila-sciences": 550.0, "lila_months": 7, "cuspai_series_b": 450.0,
    "periodic_first_days_after_seed": 7, "periodic_after_3_months": 36,
    "li_periodic-labs": [28, 110, 110], "li_lila-sciences": [147, 567, 567], "lila_li_months": 16,
    "li_citrine-informatics": [84, 84, 68], "li_mitra-chem": [58, 67, 46], "li_aionics": [17, 17, 12],
    "li_chemify": [37, 210, 210], "periodic_first_roles": 13, "periodic_first_roles_lab": 8,
    "cuspai_roles_since_series_b": 22, "cuspai_business_roles_since_series_b": 13,
    "pay_emerald-cloud-lab_laboratory_operator_i_ii_iii": [20.0, 26.0],
    "pay_emerald-cloud-lab_laboratory_operations_shift_manager": [70.0, 90.0],
    "pay_radical-ai_automation_technician": [66.0, 103.0], "pay_radical-ai_laboratory_technician": [75.0, 115.0],
    "pay_periodic-labs_laboratory_technician": [45.0, 67.0], "pay_periodic-labs_automation_engineer": [200.0, 250.0],
    "pay_periodic-labs_research_scientist_thin_films": [250.0, 350.0],
    "ecl_lab_ops": [40, 33, 23, 8, 6], "pay_ecl_scientific_operations": [105.0, 115.0],
    "periodic_gain_first_3_months": 8, "periodic_gain_after_that": 74, "periodic_months_after_that": 11,
    "ecl_pittsburgh_roles_2024": ["IT Junior Systems Administrator", "Laboratory Development Engineer I",
                                  "Laboratory Operations Shift Manager",
                                  "Laboratory Operator I, II, & III (CMU Cloud Lab)", "Scientific Operations"],
}


def check_facts(f):
    bad = {k: (v, f.get(k)) for k, v in EXPECT.items() if f.get(k) != v}
    assert not bad, f"the narration no longer matches the data (expected, found): {bad}"
    assert f["medra_growth_in_a_year"] > 2 and f["cuspai_growth_in_a_year"] > 2, f
    assert min(f["postings_per_quarter_since_2025Q4"]) >= 80, f
    assert 0.45 <= f["lila_share_since_2025Q4"] < 0.5, f
    assert all(85 <= v <= 110 for v in f["ecl_team_page"]) and f["ecl_team_page_years"] >= 6, f


# ------------------------------------------------------------------------------------ scenes
def reveal_line(ax, pts, c, col, fs=14, first_fs=12, edge=None):
    """Draw the series pts = [(x, value), ...] up to the cursor c. The line runs on to the cursor between
    two observations, but the bold number is always the latest observed value, set beside its own marker."""
    seen = [(x, v) for x, v in pts if x <= c]
    if not seen:
        return
    xs, ys = [x for x, _ in seen], [v for _, v in seen]
    later = [(x, v) for x, v in pts if x > c]
    if later:
        (xa, va), (xb, vb) = seen[-1], later[0]
        xs.append(c)
        ys.append(va + (vb - va) * (c - xa) / (xb - xa))
    ax.plot(xs, ys, "-", color=col, lw=2.2, solid_joinstyle="round", solid_capstyle="round", zorder=3)
    ax.plot([x for x, _ in seen], [v for _, v in seen], "o", ms=6.5, color=col, mec=SURFACE, mew=1.5, zorder=4)
    x, v = seen[-1]
    if not later:                                   # the end of the series: the number sits to the right
        off, ha, va_ = (8, 0), "left", "center"
    elif later[0][1] >= v:                          # the line leaves upward: the number goes below it, to the right
        off, ha, va_ = (6, -5), "left", "top"
    else:
        off, ha, va_ = (3, 6), "left", "bottom"
    ax.annotate(f"{v:.0f}", (x, v), xytext=off, textcoords="offset points", ha=ha, va=va_, fontsize=fs,
                fontweight="bold", color=INK, zorder=5, annotation_clip=False)
    if len(seen) > 1:                               # the first value stays, in the secondary ink
        x0, v0 = pts[0]
        rising = pts[1][1] >= v0
        at_edge = edge is not None and x0 < edge
        ax.annotate(f"{v0:.0f}", (x0, v0), textcoords="offset points", fontsize=first_fs, color=INK2, zorder=5,
                    xytext=(7, -9) if at_edge else (-4, 6) if rising else (0, 8), annotation_clip=False,
                    ha="left" if at_edge else "right" if rising else "center", va="top" if at_edge else "bottom")



SRC = "Source: byu-vcl PR 267, docs/startup-landscape/data, 28 Nov 2026. "


def draw_funding(fig, c, D):
    """Cumulative equity per company up to decimal year c."""
    n_new = sum(1 for s in D if s["new"])
    chrome(fig, "Two funding eras",
           "Equity raised by each company, added up at the date of each round (rounds with a disclosed amount)",
           SRC + "Grants, debt and unconfirmed rounds are left out.")
    legend_row(fig, [(BLUE, f"First round in 2024 or later ({n_new} companies)"),
                     (ORANGE, f"First round before 2024 ({len(D) - n_new} companies)")], line=True)
    ax = fig.add_axes([0.075, 0.115, 0.70, 0.645])
    ax.set_xlim(2010, 2027)
    ax.set_ylim(0, 640)
    ax.set_xticks(range(2010, 2027, 2))
    ax.set_yticks(range(0, 601, 100))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: esc(f"${v:g}M")))
    style_axes(ax)
    named = ["periodic-labs", "lila-sciences", "cuspai", "dp-technology", "emerald-cloud-lab", "citrine-informatics"]
    ends = {}
    for s in sorted(D, key=lambda s: s["slug"] in named):                 # the named lines are drawn last, on top
        col = BLUE if s["new"] else ORANGE
        xs, ys, prev, true = [], [], 0.0, 0.0
        for x, tot, amt in s["steps"]:
            if x > c:
                break
            now = prev + amt * fade(c, x, 0.10)                             # a round rises over about five weeks
            xs += [x, x]
            ys += [prev, now]
            prev, true = now, tot
        if not xs:
            continue
        xs.append(c)
        ys.append(prev)
        top = s["slug"] in named
        ax.plot(xs, ys, color=col, lw=2.2 if top else 1.3, alpha=1.0 if top else 0.42,
                solid_joinstyle="round", solid_capstyle="round", zorder=4 if top else 3)
        if top:
            ax.plot([c], [prev], "o", ms=8.5, color=col, mec=SURFACE, mew=1.8, zorder=5, clip_on=False)
            ends[s["slug"]] = (s["name"], prev, true)
    order = list(ends)
    for slug, y in zip(order, spread([ends[k][1] for k in order], 37)):
        name, v, true = ends[slug]
        if abs(y - v) > 2:
            ax.plot([c, c + 0.28], [v, y], color=MUTED, lw=0.8, zorder=2, clip_on=False)
        ax.annotate(esc(f"{name}  ${true:,.0f}M"), (c, y), xytext=(14, 0), textcoords="offset points", va="center",
                    fontsize=12.5, color=INK, annotation_clip=False, zorder=6)
    ax.axvline(c, color=AXIS, lw=0.8, zorder=1)
    month = date(int(c), 1, 1).replace(month=min(12, int((c % 1) * 12) + 1))
    atext(ax, 0.02, 0.93, f"{month:%b %Y}" if c >= 2024 else f"{int(c)}", transform=ax.transAxes, fontsize=30,
          fontweight="bold", color=AXIS, va="center")
    log = [(2024.0, ORANGE, "Through 2023: no single round above $97M (DP Technology's)"),
           (yr(date(2025, 9, 30)), BLUE, "Sep 2025: Periodic Labs opens with a $300M seed"),
           (yr(date(2025, 10, 14)), BLUE, "Mar–Oct 2025: Lila Sciences raises $550M in three rounds"),
           (yr(date(2026, 7, 20)), BLUE, "Jul 2026: CuspAI's Series B alone is $450M")]
    for i, (t0, col, s) in enumerate(log):
        a = fade(c, t0, 0.12)
        if a > 0:
            y = 0.79 - 0.085 * i
            ax.plot([0.028], [y], "o", ms=8, color=col, alpha=a, transform=ax.transAxes, zorder=6)
            atext(ax, 0.05, y, s, transform=ax.transAxes, fontsize=13, alpha=a, va="center")


def draw_team(fig, ct, cb, D):
    """Eight panels of LinkedIn members; the top row is drawn up to ct, the bottom row up to cb."""
    chrome(fig, "Teams grow after a large round, and shrink without one",
           f"LinkedIn members (archived company pages) at 8 of the {D[0]['of']} companies with a series. "
           "Vertical lines: equity rounds.",
           SRC + "A trend, not a payroll: members include alumni. Each panel has its own scale.")
    legend_row(fig, [(BLUE, "First round in 2024 or later"), (ORANGE, "First round before 2024")], line=True)
    x0, wid, gap = 0.06, 0.205, 0.0333
    for i, s in enumerate(D):
        row, col_i = divmod(i, 4)
        c = ct if row == 0 else cb
        ax = fig.add_axes([x0 + col_i * (wid + gap), 0.455 if row == 0 else 0.105, wid, 0.255])
        col = BLUE if s["new"] else ORANGE
        ymax = max(v for _, v, _ in s["pts"]) * 1.32
        ax.set_xlim(2023.5, 2027.9)                 # room on the right for the last value
        ax.set_ylim(0, ymax)
        ax.set_xticks([2024, 2025, 2026, 2027])
        ax.yaxis.set_major_locator(MaxNLocator(3, integer=True))
        style_axes(ax)
        ax.tick_params(labelsize=10.5)
        ax.set_title(s["name"], loc="left", fontsize=14, pad=6)
        px = [p[0] for p in s["pts"]]
        pv = [p[1] for p in s["pts"]]
        for x, lab in s["rounds"]:
            a = fade(c, x, 0.12)
            if a > 0:
                ax.axvline(x, color=INK2, lw=0.9, alpha=a, zorder=1)
                high = px[0] - 0.3 <= x <= px[-1] + 0.1 and np.interp(x, px, pv) > 0.5 * ymax   # the line is up there
                left = x > 2023.95 and not high
                atext(ax, x, ymax * (0.04 if high else 0.97), (lab + " " if left else " " + lab), rotation=90,
                      va="bottom" if high else "top", ha="right" if left else "left", fontsize=10.5, color=INK2,
                      alpha=a, zorder=2)
        reveal_line(ax, [(x, v) for x, v, _ in s["pts"]], c, col, edge=2023.9)


def draw_postings(fig, n, D):
    """Stacked columns of new postings per quarter; n quarters are revealed (the last one growing)."""
    counts, by_co, earlier, F = D
    chrome(fig, "Postings follow the 2025 rounds, and say who gets hired",
           "New job postings per quarter by function, 22 companies (first seen on a job board or in an archived capture)",
           SRC + f"Not drawn: DP Technology's board and {earlier} postings before 2023. Q4 2026 runs to 28 Nov.")
    legend_row(fig, [(c, FUNC_LABEL[f]) for c, f in zip(A.SLOTS6, A.FUNCTIONS)])
    ax = fig.add_axes([0.075, 0.14, 0.885, 0.62])
    ax.set_xlim(-0.6, len(QUARTERS) - 0.4)
    ax.set_ylim(0, 182)
    ax.set_yticks(range(0, 161, 40))
    ax.set_xticks(range(len(QUARTERS)))
    ax.set_xticklabels([q[4:] for q in QUARTERS])
    style_axes(ax)
    for y in range(2023, 2027):
        atext(ax, (y - 2023) * 4 + 1.5, -19.5, str(y), ha="center", va="center", fontsize=12.5, color=INK2)
    for i, q in enumerate(QUARTERS):
        g = ease(n - i)
        if g <= 0:
            continue
        bottom = 0.0
        for col, f in zip(A.SLOTS6, A.FUNCTIONS):
            h = counts[q][f] * g
            if h > 0:
                ax.bar(i, h, bottom=bottom, width=0.58, color=col, edgecolor=SURFACE, linewidth=1.6, zorder=3)
                bottom += h
        total = sum(counts[q].values())
        if total:
            atext(ax, i, bottom + 2.5, f"{total}", ha="center", va="bottom", fontsize=11.5, color=INK2, alpha=g)
    q3 = QUARTERS.index("2025Q3")
    a = fade(n, q3 + 0.5, 0.5)
    if a > 0:
        total = sum(counts["2025Q3"].values())
        k, lab = F["periodic_first_roles"], F["periodic_first_roles_lab"]
        atext(ax, 0.2, 133, f"September 2025: Periodic Labs posts its first {k} roles a week\nbefore announcing its $300M seed. "
              f"{lab} of the {k} are lab hardware\nand facilities: automation, controls, mechanical, reliability,\n"
              "robotics and systems engineers, and a facilities manager.", fontsize=12.5, va="top", alpha=a, linespacing=1.45)
        ax.plot([8.55, q3], [100, total + 13], color=MUTED, lw=0.9, alpha=a, zorder=2)
    a = fade(n, len(QUARTERS) + 0.2, 0.8)
    if a > 0:
        k, biz = F["cuspai_roles_since_series_b"], F["cuspai_business_roles_since_series_b"]
        atext(ax, 0.2, 74, f"July 2026: CuspAI, a computational company, closes a $450M\nSeries B. Since then, {biz} of its {k} new "
              "roles are in partnerships,\nprogramme and product management, marketing and talent.", fontsize=12.5, va="top",
              alpha=a, linespacing=1.45)
    q4 = QUARTERS.index("2025Q4")
    a = fade(n, len(QUARTERS) - 0.4, 0.4)
    if a > 0:
        recent = QUARTERS[q4:]
        lo = min(sum(counts[q].values()) for q in recent)
        hi = max(sum(counts[q].values()) for q in recent)
        share = sum(by_co[q]["lila-sciences"] for q in recent) / sum(sum(counts[q].values()) for q in recent)
        ax.plot([q4 - 0.35, len(QUARTERS) - 0.65], [163, 163], color=INK2, lw=1.0, alpha=a)
        atext(ax, len(QUARTERS) - 0.65, 167, f"{lo}–{hi} a quarter since the 2025 rounds, {share:.0%} of them Lila's",
              ha="right", va="bottom", fontsize=12.5, alpha=a)


def draw_pay(fig, n, D):
    """Posted pay ranges for lab roles; n rows are revealed from the lowest midpoint up."""
    chrome(fig, "What lab roles pay, as posted",
           "Base pay ranges as published, with the year first seen. Hourly rates are drawn at 2,080 hours a year.",
           SRC + "Periodic's technician is a contract role.")
    cols = [BLUE, ORANGE, AQUA]
    legend_row(fig, list(zip(cols, PAY_GROUPS)))
    ax = fig.add_axes([0.385, 0.115, 0.455, 0.645])
    ax.set_xlim(0, 360)
    ax.set_ylim(len(D) - 0.4, -0.6)
    ax.set_xticks(range(0, 361, 50))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: esc(f"${v:g}K") if v else esc("$0")))
    ax.set_yticks([])
    style_axes(ax, ygrid=False, xgrid=True)
    ax.spines["left"].set_visible(False)
    for i, p in enumerate(D):
        g = ease(n - i)
        if g <= 0:
            continue
        ax.barh(i, (p["hi"] - p["lo"]) * g, left=p["lo"], height=0.46, color=cols[p["group"]], zorder=3, lw=0)
        atext(ax, -6, i, p["label"], ha="right", va="center", fontsize=12.5, alpha=g, clip_on=False)
        atext(ax, p["lo"] + (p["hi"] - p["lo"]) * g + 5, i, f"{p['said']} · {p['year']}", ha="left", va="center",
              fontsize=12, color=INK2, alpha=g, clip_on=False)


def draw_title(fig, n, F):
    ftext(fig, 0.06, 0.80, "AI-for-materials and self-driving-lab startups", fontsize=29, fontweight="bold", va="center")
    ftext(fig, 0.06, 0.715, "Who they hire, when, and how it tracks their funding", fontsize=22, color=INK2, va="center")
    ftext(fig, 0.06, 0.645, "A readout of the survey on pull request 267, as of 28 November 2026", fontsize=15,
          color=MUTED, va="center")
    tiles = [(f"{F['companies']}", "companies in the US, Europe,\nCanada and Asia"),
             (f"{F['postings']}", f"job postings, 2014–2026,\n{F['postings_with_text']} with the full description"),
             ("2010–26", "funding rounds, from filings,\nregistries and press")]
    for i, (big, small) in enumerate(tiles):
        a = fade(n, i, 0.6)
        if a > 0:
            x = 0.06 + i * 0.30
            ftext(fig, x, 0.44, big, fontsize=64, fontweight="bold", color=BLUE, alpha=a, va="center")
            ftext(fig, x, 0.305, small, fontsize=15, color=INK2, alpha=a, va="center", linespacing=1.4)
    ftext(fig, 0.06, 0.09, "BYU Vertical Cloud Lab · github.com/vertical-cloud-lab/byu-vcl/pull/267", fontsize=13, color=MUTED)


def draw_turnover(fig, c, n, cos):
    """Emerald Cloud Lab's team page against its Laboratory Operations group, and three facts beside it."""
    chrome(fig, "Who leaves: a steady company can still lose a whole group",
           "Emerald Cloud Lab: people on its team page, and those listed under Laboratory Operations",
           SRC + "Counts from archived captures of the company's own team page.")
    legend_row(fig, [(BLUE, "Everyone on the team page"), (ORANGE, "Laboratory Operations group")], line=True)
    ax = fig.add_axes([0.075, 0.115, 0.47, 0.645])
    ax.set_xlim(2020.3, 2027.6)
    ax.set_ylim(0, 125)
    ax.set_xticks(range(2021, 2028))
    style_axes(ax)
    ecl = next(co for co in cos if co["slug"] == "emerald-cloud-lab")
    total = [(yr(h["_d"]), h["value"]) for h in ecl["_headcount"] if h.get("method") == "team-page" and h.get("value")]
    ops = [(yr(date.fromisoformat(d)), v) for d, v in ECL_LAB_OPS]
    for pts, col in ((total, BLUE), (ops, ORANGE)):
        reveal_line(ax, pts, c, col, fs=15, first_fs=12.5)
    a = fade(c, yr(date(2023, 7, 20)), 0.25)
    if a > 0:
        atext(ax, 2023.75, 30, "2023: the lab moves from South\nSan Francisco to Austin", fontsize=12, color=INK2,
              alpha=a, va="center", linespacing=1.4)
    items = [("5 of 7", "of Citrine's functional heads of 2019 were gone by the\nend of 2023, after its co-founder and chief science\nofficer left in 2022"),
             ("2", "chief executives changed: at Mattiq and at Aionics"),
             ("2", "changes of direction: Orbital to data-centre\nhardware, Tetsuwan to a biology cloud lab")]
    for i, (big, small) in enumerate(items):
        a = fade(n, i, 0.6)
        if a > 0:
            y = 0.685 - i * 0.215
            ftext(fig, 0.605, y, big, fontsize=34, fontweight="bold", color=INK, alpha=a, va="center")
            ftext(fig, 0.605, y - 0.045, small, fontsize=12.5, color=INK2, alpha=a, va="top", linespacing=1.4)


def draw_cards(fig, n, title, subtitle, items, source=""):
    """A headline and up to four numbered points, revealed one at a time."""
    chrome(fig, title, subtitle, source)
    for i, (big, head, small) in enumerate(items):
        a = fade(n, i, 0.6)
        if a > 0:
            y = 0.70 - i * (0.60 / max(len(items), 3))
            ftext(fig, 0.06, y, big, fontsize=40, fontweight="bold", color=BLUE, alpha=a, va="center")
            ftext(fig, 0.15, y + 0.028, head, fontsize=18, fontweight="bold", alpha=a, va="center")
            ftext(fig, 0.15, y - 0.042, small, fontsize=14, color=INK2, alpha=a, va="center", linespacing=1.4)


VCL_ITEMS = [
    ("1", "Nearest staffing model: Emerald Cloud Lab's hiring for Carnegie Mellon",
     "Posted in Pittsburgh in 2024: operators, a shift manager ($70–90K), a lab development engineer and a\n"
     "scientific operations role ($105–115K). Its operators in Austin are posted at $20–26 an hour."),
    ("2", "Plan for hiring to trail the money",
     "Periodic's team grew by 8 people in the three months after its seed, and by 74 in the eleven after that."),
    ("3", "Industry money arrives as stakes and consortia, not venture rounds",
     "Bruker's stake in Atinary; CuspAI's materials foundry, with more than 45 founding partners."),
]
LIMIT_ITEMS = [
    ("1", "LinkedIn counts include alumni", "They show which way a team is moving, not how many people it pays."),
    ("2", "Archive coverage is uneven", "Posting counts and team-page counts are lower bounds; trends are firmer than levels."),
    ("3", "No per-person histories", "Who joined and left, person by person, was not collected: that needs a signed-in LinkedIn search."),
    ("4", "Three companies have no team-size series", "Radical AI, Tetsuwan and Deep Principle."),
]


# ------------------------------------------------------------------------------------ rendering
class Canvas:
    def __init__(self, dpi):
        self.fig = plt.figure(figsize=(W_IN, H_IN), dpi=dpi)

    def frame(self, draw, *args):
        self.fig.clf()
        draw(self.fig, *args)
        self.fig.canvas.draw()
        return np.asarray(self.fig.canvas.buffer_rgba())[..., :3].copy()


def layout_problems(fig):
    """Text that runs off the canvas, and pairs of texts that overlap, in the frame just drawn."""
    import matplotlib.text
    r = fig.canvas.get_renderer()
    boxes = [(t.get_text(), t.get_window_extent(r)) for t in fig.findobj(matplotlib.text.Text)
             if t.get_visible() and t.get_text().strip() and (t.get_alpha() is None or t.get_alpha() > 0.5)]
    boxes = [(s, b) for s, b in boxes if b.width > 0 and b.x1 > 0 and b.y1 > 0]
    out = [("off canvas", s) for s, b in boxes
           if b.x0 < 2 or b.x1 > fig.bbox.width - 6 or b.y0 < 2 or b.y1 > fig.bbox.height - 2]
    for i, (sa, a) in enumerate(boxes):
        for sb, b in boxes[i + 1:]:
            if min(a.x1, b.x1) - max(a.x0, b.x0) > 2 and min(a.y1, b.y1) - max(a.y0, b.y0) > 2:
                out.append(("overlap", sa, sb))
    return out


def lerp(keys, t):
    """Piecewise-linear schedule: keys = [(t, value), ...]."""
    ts, vs = zip(*keys)
    return float(np.interp(t, ts, vs))


def gif_scenes(cos, rows):
    fund, team, post, pay = prep_funding(cos), prep_team(cos), prep_postings(rows, facts(cos, rows)), prep_pay(rows)
    return {
        "funding_eras": (11.5, lambda t: (draw_funding, lerp([(0, 2010), (2.3, 2023), (8.0, END)], t), fund)),
        "team_size_after_rounds": (10.5, lambda t: (draw_team, lerp([(0, 2023.5), (7.0, END + 0.02)], t),
                                                    lerp([(0, 2023.5), (7.0, END + 0.02)], t), team)),
        "postings_by_function": (12.5, lambda t: (draw_postings, lerp([(0, 0), (6.5, 16), (7.7, 17)], t), post)),
        "posted_pay_lab_roles": (11.0, lambda t: (draw_pay, lerp([(0, 0), (6.5, 14)], t), pay)),
    }


def write_gif(name, dur, at, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    tmp = os.path.join(WORK, "gif", name)
    os.makedirs(tmp, exist_ok=True)
    cv, last, n, seen = Canvas(GIF_DPI), None, int(round(dur * GIF_FPS)), set()
    from PIL import Image
    for i in range(n):
        draw, *args = at(i / GIF_FPS)
        key = tuple(round(a, 4) for a in args if isinstance(a, float))
        if key != last:
            img = Image.fromarray(cv.frame(draw, *args))
            last = key
            for p in layout_problems(cv.fig):
                if p not in seen:
                    seen.add(p)
                    print(f"  {name} frame {i}: {p}", flush=True)
        img.save(os.path.join(tmp, f"{i:04d}.png"))
    plt.close(cv.fig)
    out = os.path.join(out_dir, name + ".gif")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(GIF_FPS), "-i", os.path.join(tmp, "%04d.png"),
                    "-vf", "split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];"
                           "[b][p]paletteuse=dither=none:diff_mode=rectangle", "-loop", "0", out], check=True)
    img.save(os.path.join(out_dir, name + ".png"))                          # the last frame, as a still
    return out


def gifs(only=()):
    cos, rows = A.load(), postings()
    check_facts(facts(cos, rows))
    for name, (dur, at) in gif_scenes(cos, rows).items():
        if only and name not in only:
            continue
        out = write_gif(name, dur, at, GIF_DIR)
        print(f"{out}: {os.path.getsize(out) / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    cmd = sys.argv[1] if sys.argv[1:] else "facts"
    if cmd == "facts":
        f = facts()
        check_facts(f)
        print(json.dumps(f, indent=1))
    elif cmd == "gifs":
        gifs(sys.argv[2:])
    else:
        import animate_video                                                # the narrated video: tts, video, check
        animate_video.main(cmd)
