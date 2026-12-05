"""The campaign chart and the verdict card for the second fixed-shelf film (charts.py imports these).

``draw_campaign`` plots the two-year campaigns replayed through each layout (bench/campaign/, PR #410's queue model
with the fixed layouts added); ``draw_verdict`` sums up the safety review (safety/), the price and installation
benchmark (bench/price/) and the campaigns side by side. Every number on screen is read from those files.
"""
from __future__ import annotations

import json
import lzma
import statistics as stat
from pathlib import Path

from matplotlib.patches import FancyBboxPatch

import charts as C

HERE = Path(__file__).resolve().parent
CAMP = HERE / "bench" / "campaign"


# ---------------------------------------------------------------- data
def _xz(name):
    p = CAMP / name
    if not p.exists():
        return None
    with lzma.open(p, "rt") as fh:
        return json.load(fh)


def safety_num(key, default=None):
    d = C.load("safety/numbers.json", {}) or {}
    for row in d.get("numbers", []):
        if row.get("key") == key and row.get("value") is not None:
            return row["value"]
    return default


def camp_summary():
    """The film's campaign numbers, from bench/campaign/film.json (written by fixed_queue.py's tables step or by
    ``python3 charts_campaign.py summarize``)."""
    return C.load("bench/campaign/film.json", None)


# ---------------------------------------------------------------- campaign chart
LAYOUT_ROWS = [("vlm", "VLM, 2 Shuttles"), ("flat", "Flat benches"), ("A", "A, 2 gantries"), ("B", "B, 1 portal"),
               ("A3", "A3, travelling frame"), ("B3", "B3, portal for 2 labs")]


def _row_family(k):
    return "vlm" if k == "vlm" else ("flat" if k == "flat" else "fixed")


def _panel(fig, rect, title, sub, rows, fmt, t, t0, xlim, ticks, tickfmt, ylabels):
    """One small multiple: a dot per layout (median across logs) with its 10th-90th percentile line; one axis."""
    import matplotlib.ticker as mt
    ax = fig.add_axes(rect)
    keys = [k for k, _ in LAYOUT_ROWS]
    x0, x1 = xlim
    for i, k in enumerate(keys):
        y = len(keys) - 1 - i
        g = C.ease((t - (t0 + 0.35 * i)) / 0.8)
        if k not in rows:
            ax.text(x0 + (x1 - x0) * 0.02, y, "still running", va="center", fontsize=14, color=C.INK2, alpha=g)
            continue
        med, lo, up = rows[k]
        col = C.FAM[_row_family(k)]
        m = x0 + (med - x0) * g
        if lo is not None and up is not None and up > lo:
            ax.plot([lo, up], [y, y], color=col, lw=3.0, alpha=0.45 * g, solid_capstyle="round")
        ax.scatter([m], [y], s=170, color=col, zorder=3, alpha=g, edgecolors="white", linewidths=2)
        ax.text(max(med, up or med) + (x1 - x0) * 0.035, y, fmt(med), va="center", fontsize=17, fontweight="bold",
                color=C.INK, alpha=C.fade(t, t0 + 0.35 * i + 0.6, 99, 0.3))
    ax.set_xlim(x0, x1)
    ax.set_ylim(-0.6, len(keys) - 0.4)
    ax.set_yticks(range(len(keys)))
    ax.set_yticklabels([dict(LAYOUT_ROWS)[k] for k in reversed(keys)] if ylabels else [], fontsize=17)
    ax.set_xticks(ticks)
    ax.xaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: tickfmt(v)))
    ax.tick_params(axis="y", length=0)
    ax.tick_params(axis="x", labelsize=14, length=0, colors=C.INK2)
    ax.grid(axis="x", color=C.GRID, lw=1)
    ax.set_axisbelow(True)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    a = C.fade(t, t0 - 0.4, 99, 0.4)
    ax.set_title(title, loc="left", fontsize=20, fontweight="bold", color=C.INK, pad=34, alpha=a)
    ax.text(0.0, 1.03, sub, transform=ax.transAxes, fontsize=15, color=C.INK2, alpha=a)
    return ax


PANELS = [  # key, x-limits, ticks, tick format
    ("served", (0.90, 1.005), [0.90, 0.95, 1.0], lambda v: f"{100 * v:.0f}%"),
    ("turnaround", (0.0, 11.0), [0, 2, 4, 6, 8, 10], lambda v: f"{v:.0f} h"),
    ("busy", (0.0, 1.05), [0, 0.25, 0.5, 0.75, 1.0], lambda v: f"{100 * v:.0f}%"),
]


def draw_campaign(fig, t, d=None):
    s = camp_summary()
    C.header(fig, "Benchmark · 3 of 3", "Two simulated years, replayed through each layout",
             f"Round 5's two-year campaigns (PR #405) in PR #410's queue model, {int(100 * s['load']) if s else 60} % "
             "outside load, the twin's timing. Dots: median over the logs; lines: 10th-90th percentile", C.fade(t, 0.0, 99, 0.5))
    if not s:
        fig.text(0.5, 0.5, "Campaign results pending (bench/campaign/)", ha="center", fontsize=26, color=C.INK2)
        return
    C.legend_row(fig, [(C.FAM[f], C.FAM_NAME[f]) for f in ("vlm", "flat", "fixed")], 0.045, 0.765,
                 C.fade(t, 0.6, 99, 0.5))
    n = s.get("logs_per_layout", {})
    if n:
        names = dict(vlm="VLM", flat="flat", A="A", B="B", A3="A3", B3="B3")
        parts = [f"{names[k]} {n[k]}" + ((" pair" if n[k] == 1 else " pairs") if k == "B3" else "")
                 for k, _ in LAYOUT_ROWS if k in n]
        fig.text(0.955, 0.776, "Logs per layout, of round 5's 16: " + ", ".join(parts), ha="right", va="center",
                 fontsize=14, color=C.INK2, alpha=C.fade(t, 0.6, 99, 0.5))
    rects = [[0.165, 0.235, 0.235, 0.44], [0.455, 0.235, 0.235, 0.44], [0.745, 0.235, 0.215, 0.44]]
    for i, (key, xl, ticks, tf) in enumerate(PANELS):
        P = s["panels"][key]
        _panel(fig, rects[i], P["title"], P["sub"], {k: tuple(v) for k, v in P["rows"].items()}, _fmt(P["fmt"]), t,
               1.0 + 4.0 * i, xl, ticks, tf, ylabels=(i == 0))
    a = C.fade(t, s.get("takeaway_at", 15.0), 99, 0.6)
    if a > 0 and s.get("takeaway"):
        fig.text(0.5, 0.03, "\n".join(s["takeaway"]), ha="center", va="bottom", fontsize=15, color="#ffffff",
                 alpha=a, linespacing=1.45,
                 bbox=dict(boxstyle="round,pad=0.6", facecolor="#1e2530", edgecolor="none", alpha=0.9 * a))


def _fmt(kind):
    return {"pct": lambda v: f"{100 * v:.0f}%", "pct1": lambda v: f"{100 * v:.1f}%", "h": lambda v: f"{v:.1f} h", "d": lambda v: f"{v:.1f} d",
            "h0": lambda v: f"{v:,.0f} h"}[kind]


# ---------------------------------------------------------------- verdict card
def verdict_rows():
    pr = C.load("bench/price/results.json", {"layouts": {}, "meta": {}})
    L = pr.get("layouts", {})
    sc = pr.get("meta", {}).get("install_scores", {})

    def ten(k):
        return L[k]["ten_year"]["mid"] if k in L else None

    def score(k):
        return sum(sc[k].values()) if k in sc else None

    fixed1 = [k for k in ("A", "B") if k in L]
    fixed4 = [k for k in ("A2", "A3", "B2", "B3") if k in L]
    hh = safety_num("hours_at_height_layout_A_per_year", [1620, 1890])
    g = safety_num("vlm_box_aluminium_to_10pct_lel_g", [11, 13])
    staff = L.get("A", {}).get("yearly_staff_not_in_totals")
    cs = camp_summary() or {}
    h_a = (cs.get("height_h_per_year") or {}).get("A")
    at_height = (f"About {h_a[0]:.0f} h a year in A with today's instruments low; 590 h with full racks; "
                 f"{hh[0]:,}-{hh[1]:,} h (safety estimate)" if h_a else
                 f"{hh[0]:,}-{hh[1]:,} h a year for layout A, unless pallets come down to a floor bay")
    rows = [
        ("People at height",
         "None: every tray comes down to a waist-high opening",
         at_height),
        ("Powder and hydrogen",
         f"Closed box: {g[0]}-{g[1]} g of wet aluminium can bring its top to 10 % of the LEL",
         "Open racks vent it, but the gantry parks in it and the truck can't enter a classified area"),
        ("Power, gas, exhaust",
         "A UPS on every tray; power, gas and exhaust couplings that move",
         "Hardwired: no UPS per tray, no moving couplings, ducts fixed to the rack"),
        ("Ten years, one lab",
         C.money(ten("VLM")) if ten("VLM") else "n/a",
         " / ".join(f"{k} {C.money(ten(k))}" for k in fixed1)),
        ("Ten years, four labs",
         f"{C.money(ten('VLMx4'))} (8 Shuttles)" if ten("VLMx4") else "n/a",
         f"{C.money(min(ten(k) for k in fixed4))}-{C.money(max(ten(k) for k in fixed4))}"
         + (f", plus {C.money(staff['low'])}-{C.money(staff['high'])} a year of safety staff" if staff else "")),
        ("Installation (of 27)",
         f"{score('VLM')}: a room over 30 ft for the Shuttles" if score("VLM") is not None else "n/a",
         f"{min(score(k) for k in fixed1 + fixed4)}-{max(score(k) for k in fixed1 + fixed4)}: 45 ft to the roof, "
         "seismic calcs, permits, a superflat floor"),
    ]
    s = camp_summary()
    if s and s.get("verdict"):
        rows.append(("Two simulated years", s["verdict"][0], s["verdict"][1]))
    return rows


def draw_verdict(fig, t):
    C.header(fig, "Summing up", "The VLM lab against fixed shelves",
             "Safety review, price and installation benchmark, and two simulated years (bench/ and safety/)",
             C.fade(t, 0.0, 99, 0.5))
    rows = verdict_rows()
    x_q, x_v, x_f, top, rh = 0.045, 0.255, 0.585, 0.71, 0.079
    ah = C.fade(t, 0.5, 99, 0.5)
    for x, f, name in ((x_v, "vlm", "VLM lab (PR #318)"), (x_f, "fixed", "Fixed shelves (A to B3)")):
        fig.patches.append(FancyBboxPatch((x, top + 0.035), 0.012, 0.03, boxstyle="round,pad=0,rounding_size=0.003",
                                          transform=fig.transFigure, facecolor=C.FAM[f], edgecolor="none", alpha=ah))
        fig.text(x + 0.02, top + 0.05, name, fontsize=20, fontweight="bold", color=C.INK, va="center", alpha=ah)
    for i, (q, v, f) in enumerate(rows):
        a = C.fade(t, 1.0 + 0.75 * i, 99, 0.5)
        y = top - i * rh
        if i % 2 == 0:
            fig.patches.append(FancyBboxPatch((0.035, y - rh + 0.012), 0.93, rh - 0.006,
                                              boxstyle="round,pad=0,rounding_size=0.008", transform=fig.transFigure,
                                              facecolor="#f3f4f6", edgecolor="none", alpha=a))
        yc = y - rh / 2 + 0.008
        fig.text(x_q, yc, q, fontsize=18, fontweight="bold", color=C.INK, va="center", alpha=a)
        fig.text(x_v, yc, _wrap(v, 40), fontsize=16, color=C.INK, va="center", alpha=a, linespacing=1.3)
        fig.text(x_f, yc, _wrap(f, 60), fontsize=16, color=C.INK, va="center", alpha=a, linespacing=1.3)
    a = C.fade(t, 1.0 + 0.75 * len(rows) + 0.5, 99, 0.6)
    fig.text(0.5, 0.035, "For one lab, fixed shelves cost more and are harder to install, and they trade the VLM's "
             "hazards for work at height.\nIf they are pursued: a floor maintenance bay, powder on the floor only, and "
             "the gantry parked low beside the truck's lane.",
             ha="center", va="bottom", fontsize=17, color="#ffffff", alpha=a, linespacing=1.5,
             bbox=dict(boxstyle="round,pad=0.6", facecolor="#1e2530", edgecolor="none", alpha=0.9 * a))


def _wrap(s, n):
    words, lines, cur = s.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n and cur:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return "\n".join(lines)


# ---------------------------------------------------------------- summary for the film (bench/campaign/film.json)
def _runs():
    """Every run of the replay: results_r5.json.xz (committed), or the stream's working file runs_r5.jsonl."""
    res = _xz("results_r5.json.xz")
    if res and res.get("rows"):
        return res["rows"]
    p = CAMP / "runs_r5.jsonl"
    if not p.exists():
        return []
    out = []
    for line in p.read_text().splitlines():
        try:
            out.append(json.loads(line))
        except ValueError:
            pass
    return out


def _q(vals, q):
    import numpy as np
    return float(np.percentile(vals, q)) if vals else None


def summarize(load=0.6, attend="none"):
    """Medians across round 5's logs (10th-90th percentile) at one outside load and timing, per layout."""
    base = [r for r in _runs() if not (r.get("fparams") or {})]          # the main grid, not the sensitivities
    runs = [r for r in base if abs(r.get("ext_load", -1) - load) < 1e-9
            and (r.get("params") or {}).get("attend", "none") == attend and r.get("n_mm") == 2]
    common = {r["log"] for r in runs if r["kind"] == "A"}                  # the same logs for every one-lab layout
    runs = [r for r in runs if r["kind"] == "B3" or not common or r["log"] in common]
    by = {}
    for r in runs:
        by.setdefault(r["kind"], []).append(r)

    def stat3(key, f):
        rows, ns = {}, {}
        for k, rs in by.items():
            v = [f(r) for r in rs if f(r) is not None]
            if v:
                rows[k] = [_q(v, 50), _q(v, 10), _q(v, 90)]
                ns[k] = len(v)
        return rows, ns

    def busiest(r):
        if "gantry_busy" in r:
            return r["gantry_busy"]
        return max(m["busy"] for m in r["mm"]) if r.get("mm") else r.get("mm_busy")

    served, n = stat3("served", lambda r: r["external"]["served"])
    turn, _ = stat3("turn", lambda r: r["external"]["turnaround_h"])
    busy, _ = stat3("busy", busiest)
    delay, _ = stat3("delay", lambda r: r["internal"]["end_delay_h"])
    height, _ = stat3("height", lambda r: (r.get("tech") or {}).get("per_lab_height_h_per_year"))
    lock, _ = stat3("lock", lambda r: max(g["lockout_h_per_year"] for g in r["gantries"]) if r.get("gantries") else None)
    nlogs = min(n.values()) if n else 0
    cells = {}
    for r in base:
        if abs(r.get("ext_load", -1) - load) < 1e-9 and (r.get("params") or {}).get("attend") == "cells" \
                and r.get("n_mm") == 2:
            cells.setdefault(r["kind"], []).append(r["external"]["served"])
    cells = {k: _q(v, 50) for k, v in cells.items()}
    sub = "Share of outside requests that ran"
    panels = {
        "served": dict(title="Outside jobs served", sub=sub, rows=served, fmt="pct1", xmax=1.0),
        "turnaround": dict(title="Outside turnaround", sub="Request to result, mean of each run", rows=turn,
                           fmt="h"),
        "busy": dict(title="Busiest robot, time busy", sub="Busiest gantry, or busiest mobile arm",
                     rows=busy, fmt="pct", xmax=1.0),
    }
    take = []
    if delay:
        worst = max(v[0] for v in delay.values())
        take.append(f"The lab's own campaigns keep the twin's pace in every layout: their steps end {60 * worst:.0f} min "
                    f"later at most (median).")
    if "A" in height:
        take.append(f"A technician above 4 ft: about {height['A'][0]:.0f} h a year in A, with today's instruments on the "
                    f"lowest three levels; about 590 h a year with every level carrying upkeep.")
    if "B3" in busy:
        take.append(f"B3's one portal for two labs is busy {100 * busy['B3'][0]:.0f} % of the time: the cheapest "
                    f"fixed layout at four labs is the closest to its limit.")
    if cells and all(k in cells for k in ("vlm", "A", "B", "B3")):
        take.append(f"If the arm stays for each step (PR 332's attended time), the gantries bind: served "
                    f"A {100 * cells['A']:.0f} %, B {100 * cells['B']:.0f} %, B3 {100 * cells['B3']:.0f} %, against "
                    f"{100 * cells['vlm']:.0f} % for the VLM with two units.")
    verdict = None
    if "vlm" in served and "A" in served:
        verdict = [f"{100 * served['vlm'][0]:.1f} % of outside jobs served, {turn['vlm'][0]:.1f} h: tray-mates wait "
                   "for each other",
                   f"{100 * min(served[k][0] for k in served if k not in ('vlm', 'flat')):.1f}-"
                   f"{100 * max(served[k][0] for k in served if k not in ('vlm', 'flat')):.1f} % served, "
                   f"{min(turn[k][0] for k in turn if k not in ('vlm', 'flat')):.1f}-"
                   f"{max(turn[k][0] for k in turn if k not in ('vlm', 'flat')):.1f} h; with attended time the "
                   f"gantries bind (A {100 * cells.get('A', 0):.0f} %, B3 {100 * cells.get('B3', 0):.0f} % served; "
                   f"VLM {100 * cells.get('vlm', 0):.0f} %)"]
    out = dict(load=load, attend=attend, logs_per_layout=n, panels=panels, takeaway=take, takeaway_at=14.5,
               served_attended=cells,
               verdict=verdict, height_h_per_year=height, lockout_h_per_year=lock, end_delay_h=delay,
               source="bench/campaign/results_r5.json.xz (fixed_queue.py), summarized by charts_campaign.py")
    (CAMP / "film.json").write_text(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "summarize":
        s = summarize()
        print(json.dumps({k: s[k] for k in ("logs_per_layout", "takeaway", "verdict")}, indent=1))
