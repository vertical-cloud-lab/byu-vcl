"""Tables and figures from the saved runs: python3 report.py (or python3 fixed_queue.py tables).

Reads results_r5.json.xz (all rows; fixed_queue.py merge writes it from the phase files) and writes tables_r5.md,
turnaround_r5.png and gantry_r5.png. Medians over the logs, 10th-90th percentile in brackets, as PR 410's tables.
"""
from __future__ import annotations

import json
import lzma
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAMILY = {"vlm": "#257de0", "flat": "#f47230", "A": "#00b894", "A3": "#00b894", "B": "#f2a600", "B3": "#f2a600"}
NAME = {"vlm": "VLM", "flat": "flat", "A": "A", "A3": "A3", "B": "B", "B3": "B3"}
ORDER = [("vlm", 1), ("vlm", 2), ("flat", 1), ("flat", 2), ("A", 1), ("A", 2), ("A3", 2), ("B", 1), ("B", 2),
         ("B3", 2)]
TIMING = {"none": "the twin's timing (a load and an unload a step)",
          "cells": "PR 332's attended time (the arm stays for its share of each step; the powder line in a cell)"}


def load(path):
    with lzma.open(path, "rt") as fh:
        return json.load(fh)


def label(kind, n):
    if kind == "B3":
        return "B3 (two labs) + %d units a lab" % n
    if kind in ("A", "B", "A3"):
        return "%s + %d floor unit%s" % (NAME[kind], n, "s" if n > 1 else "")
    return "%s + %d unit%s" % (NAME[kind], n, "s" if n > 1 else "")


def q(v, f):
    v = sorted(x for x in v if x is not None)
    if not v:
        return None
    i = f * (len(v) - 1)
    lo = int(i)
    hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (i - lo)


def med(v, fmt="{:.2f}", pct=False, interval=True):
    v = [x for x in v if x is not None]
    if not v:
        return "-"
    f = (lambda x: "{:.0f} %".format(100 * x)) if pct else (lambda x: fmt.format(x))
    m = f(q(v, 0.5))
    if not interval:
        return m
    a, b = f(q(v, 0.1)), f(q(v, 0.9))
    return m if a == b == m else "%s (%s-%s)" % (m, a.replace(" %", ""), b.replace(" %", "") + (" %" if pct else ""))


def groups(rows):
    g = defaultdict(list)
    for r in rows:
        g[(r["params"].get("attend", "none"), r["kind"], r["n_mm"], r["ext_load"])].append(r)
    return g


def metrics(rs):
    m = defaultdict(list)
    for r in rs:
        e = r["external"]
        m["mm"].append(r["mm_busy"])
        m["gantry"].append(r.get("gantry_busy"))
        m["opening"].append(max(o["busy"] for o in r["openings"].values()) if r.get("openings") else None)
        m["int_delay"].append(r["internal"]["end_delay_h"])
        m["late"].append(r["atomizer_late"])
        m["served"].append(e["served"])
        m["per_day"].append(e.get("done_per_day_per_lab"))
        m["turn"].append(e["turnaround_h"])
        m["turn95"].append(e["turnaround_p95_h"])
        m["away"].append(e["turned_away"] / max(e["offered"], 1) if e["offered"] else None)
        v = r.get("visits", {})
        m["visits"].append(v.get("per_year"))
        m["vwait"].append(v.get("wait_mean_h"))
        m["vperson"].append(v.get("person_h_per_year"))
        if r.get("gantries"):
            m["lock"].append(max(g["lockout_h_per_year"] for g in r["gantries"]))
            m["gdown"].append(max(g["down_h_per_year"] for g in r["gantries"]))
            m["truck"].append(r["truck"]["busy"])
            m["truck_visits"].append(r["truck"]["visits_per_year"])
            m["height"].append(r["tech"]["per_lab_height_h_per_year"])
            m["raised"].append(r["tech"]["raised_h_per_year"] / r.get("labs", 1))
            m["relay_mm"].append(r["relays_per_day"]["mm"] / r.get("labs", 1))
            m["relay_g"].append(r["relays_per_day"]["gantry"] / r.get("labs", 1))
            m["g_tasks"].append(sum(g["tasks_per_day"] for g in r["gantries"]) / r.get("labs", 1))
            m["move"].append(max(g["move_share"] for g in r["gantries"]))
    return m


def tables(rows, logs_note: str) -> str:
    g = groups(rows)
    loads = sorted({k[3] for k in g})
    out = ["# Fixed shelves against the VLM and flat layouts: round 5's two-year campaigns (issue #505)", "",
           "Written by `python3 report.py` from `results_r5.json.xz`. " + logs_note + " Medians over the logs, "
           "10th-90th percentile in brackets. Upkeep visits (PR 318's) are in every layout. 'Units' are the "
           "MiR250 + UR12e mobile manipulators (in the fixed layouts they serve the floor machines and the handoff "
           "shelf only). B3 is two labs in one facility, sharing one travelling portal and one truck: its outside "
           "jobs a day and technician hours are per lab.", ""]
    for mode in ("none", "cells"):
        out += ["## Timing: " + TIMING[mode], "",
                "| Outside load | Layout | Units busy | Busiest gantry busy | Busiest opening busy | Internal steps end "
                "later than the twin's, mean (h) | Atomizer runs off their slot (sum) | Outside jobs served | Outside "
                "jobs a day (a lab) | Outside turnaround (h) | Outside turnaround, 95th pct (h) |",
                "|---|---|---|---|---|---|---|---|---|---|---|"]
        for ext in loads:
            for kind, n in ORDER:
                rs = g.get((mode, kind, n, ext))
                if not rs:
                    continue
                m = metrics(rs)
                ext_on = ext > 0
                out.append("| %d %% | %s | %s | %s | %s | %s | %d; %d of %d logs | %s | %s | %s | %s |" % (
                    round(100 * ext), label(kind, n), med(m["mm"], pct=True), med(m["gantry"], pct=True),
                    med(m["opening"], pct=True), med(m["int_delay"]), sum(m["late"]),
                    sum(1 for x in m["late"] if x), len(rs),
                    ("%.1f %%" % (100 * q(m["served"], 0.5))) if ext_on else "-",
                    med(m["per_day"], "{:.0f}", interval=False) if ext_on else "-",
                    med(m["turn"], "{:.1f}") if ext_on else "-", med(m["turn95"], "{:.1f}", interval=False)
                    if ext_on else "-"))
        out += ["", "Upkeep, gantries and the truck:", "",
                "| Outside load | Layout | Upkeep visits a year (a lab) | Visit's wait for its resources, mean (h) "
                "| Gantry lockout, busiest gantry (h a year) | Gantry down for its own upkeep (h a year) | Truck busy "
                "| Technician hours at height a year (a lab) | Gantry tasks a day (a lab) | Relays a day, units / "
                "gantries (a lab) | Gantry's busy time spent moving |",
                "|---|---|---|---|---|---|---|---|---|---|---|"]
        for ext in loads:
            for kind, n in ORDER:
                rs = g.get((mode, kind, n, ext))
                if not rs:
                    continue
                m = metrics(rs)
                fx = bool(m["lock"])
                out.append("| %d %% | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                    round(100 * ext), label(kind, n), med(m["visits"], "{:.0f}", interval=False),
                    med(m["vwait"], "{:.2f}"), med(m["lock"], "{:.0f}") if fx else "-",
                    med(m["gdown"], "{:.0f}", interval=False) if fx else "-",
                    med(m["truck"], pct=True, interval=False) if fx else "-",
                    med(m["height"], "{:.1f}", interval=False) if fx else "-",
                    med(m["g_tasks"], "{:.0f}", interval=False) if fx else "-",
                    ("%s / %s" % (med(m["relay_mm"], "{:.1f}", interval=False), med(m["relay_g"], "{:.1f}",
                                                                                   interval=False))) if fx else "-",
                    med(m["move"], pct=True, interval=False) if fx else "-"))
        out.append("")
    return "\n".join(out) + "\n"


def headline(rows, ext=0.6) -> str:
    """The README's table: one row per layout at one outside load, both timings."""
    g = groups(rows)
    out = []
    for mode in ("none", "cells"):
        out += ["**%s, %d %% outside load:**" % ("The twin's timing" if mode == "none" else "PR 332's attended time",
                                                 round(100 * ext)), "",
                "| Layout | Logs | Outside jobs served | Request to sample back (h): mean, 95th pct | Busiest gantry or opening "
                "busy | Units busy | Atomizer runs late (sum) | Gantry lockout (h a year) | Truck busy | Technician at "
                "height (h a year, a lab) |", "|---|---|---|---|---|---|---|---|---|---|"]
        for kind, n in ORDER:
            rs = g.get((mode, kind, n, ext))
            if not rs:
                continue
            m = metrics(rs)
            fx = bool(m["lock"])
            busiest = med(m["gantry"], pct=True) + " (gantry)" if fx else med(m["opening"], pct=True) + " (opening)" \
                if m["opening"][0] is not None else "-"
            out.append("| %s | %d | %.1f %% | %s, %s | %s | %s | %d | %s | %s | %s |" % (
                label(kind, n), len(rs), 100 * q(m["served"], 0.5), med(m["turn"], "{:.1f}"),
                med(m["turn95"], "{:.1f}", interval=False), busiest, med(m["mm"], pct=True), sum(m["late"]),
                med(m["lock"], "{:.0f}") if fx else "-", med(m["truck"], pct=True, interval=False) if fx else "-",
                med(m["height"], "{:.0f}", interval=False) if fx else "-"))
        out.append("")
    return "\n".join(out)


def figure_turnaround(rows, path, ext=0.6):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    g = groups(rows)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.6), sharey=True)
    ink, ink2 = "#222222", "#666666"
    present = [(k, n) for k, n in ORDER if any((md, k, n, ext) in g for md in ("none", "cells"))]
    ys = {c: i for i, c in enumerate(reversed(present))}
    for ax, mode in zip(axes, ("none", "cells")):
        xmax = 0
        for (kind, n), y in ys.items():
            rs = g.get((mode, kind, n, ext))
            if not rs:
                continue
            m = metrics(rs)
            md, lo, hi = q(m["turn"], 0.5), q(m["turn"], 0.1), q(m["turn"], 0.9)
            xmax = max(xmax, hi)
            ax.plot([lo, hi], [y, y], color=FAMILY[kind], lw=2, solid_capstyle="round", zorder=2)
            ax.scatter([md], [y], s=70, color=FAMILY[kind], edgecolor="white", linewidth=2, zorder=3,
                       marker="s" if kind in ("A3", "B3") else "o")
            ax.text(hi, y + 0.02, "  %.1f h, %.1f %% served" % (md, 100 * q(m["served"], 0.5)), va="center",
                    ha="left", fontsize=9, color=ink)
        ax.set_xlim(0, xmax * 1.55 + 1)
        ax.set_title(("The twin's timing" if mode == "none" else "PR 332's attended time") + ", %d %% outside load"
                     % round(100 * ext), fontsize=11, color=ink, loc="left")
        ax.set_xlabel("Outside job, request to sample back (h): median of the logs' means, 10th-90th pct",
                      fontsize=9, color=ink2)
        ax.grid(axis="x", color="#e6e6e6", lw=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color("#bbbbbb")
        ax.tick_params(colors=ink2, labelsize=9, length=0)
    axes[0].set_yticks(list(ys.values()))
    axes[0].set_yticklabels([label(*c) for c in ys], fontsize=9.5, color=ink)
    fig.text(0.01, 0.01, "Colour: layout family (blue VLM, orange flat, green fixed A family, yellow fixed B family); "
             "squares: one travelling gantry (A3, B3). Round 5 logs, upkeep visits in every layout.",
             fontsize=8.5, color=ink2)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(path, dpi=130, facecolor="white")
    plt.close(fig)


def figure_gantry(rows, path, ext=0.6):
    """The busiest gantry's busy share at one outside load, per fixed layout, with its lockout hours."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    g = groups(rows)
    ink, ink2 = "#222222", "#666666"
    fixed = [c for c in ORDER if c[0] in ("A", "A3", "B", "B3") and c[1] == 2]
    ys = {c: i for i, c in enumerate(reversed(fixed))}
    fig, axes = plt.subplots(1, 2, figsize=(13, 3.9), sharey=True)
    for ax, mode in zip(axes, ("none", "cells")):
        for (kind, n), y in ys.items():
            rs = g.get((mode, kind, n, ext))
            if not rs:
                continue
            m = metrics(rs)
            md, lo, hi = (100 * q(m["gantry"], f) for f in (0.5, 0.1, 0.9))
            ax.plot([lo, hi], [y, y], color=FAMILY[kind], lw=2, solid_capstyle="round", zorder=2)
            ax.scatter([md], [y], s=70, color=FAMILY[kind], edgecolor="white", linewidth=2, zorder=3,
                       marker="s" if kind in ("A3", "B3") else "o")
            ax.text(hi + 1.5, y, "%.0f %% busy; locked out %.0f h a year" % (md, q(m["lock"], 0.5)), va="center",
                    fontsize=9, color=ink)
        ax.set_xlim(0, 135)
        ax.set_xticks([0, 20, 40, 60, 80, 100])
        ax.set_title(("The twin's timing" if mode == "none" else "PR 332's attended time")
                     + ", %d %% outside load" % round(100 * ext), fontsize=11, color=ink, loc="left")
        ax.set_xlabel("Busiest gantry's busy share of the two years (%): median, 10th-90th pct", fontsize=9,
                      color=ink2)
        ax.grid(axis="x", color="#e6e6e6", lw=0.8)
        ax.set_axisbelow(True)
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
        ax.spines["bottom"].set_color("#bbbbbb")
        ax.tick_params(colors=ink2, labelsize=9, length=0)
    axes[0].set_yticks(list(ys.values()))
    axes[0].set_yticklabels([label(*c) for c in ys], fontsize=9.5, color=ink)
    fig.text(0.01, 0.01, "A: two gantries (one a system), the busier shown; B: one portal for both faces; A3: one "
             "travelling frame for the row; B3: one travelling portal for two labs.\nLockout: hours a year the truck "
             "keeps the gantry out, all of them on weekday day shifts (2,080 h a year).", fontsize=8.5, color=ink2)
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    fig.savefig(path, dpi=130, facecolor="white")
    plt.close(fig)


MAIN = [("vlm", 2), ("flat", 2), ("A", 2), ("B", 2), ("A3", 2)]


def common_logs(rows):
    """Like for like: in each (timing, load) keep only the logs every main layout has (B3's pairs are kept)."""
    sets = {}
    for (mode, kind, n, ext), rs in groups(rows).items():
        if (kind, n) in MAIN:
            got = {r["log"] for r in rs}
            sets[(mode, ext)] = got if (mode, ext) not in sets else sets[(mode, ext)] & got
    return [r for r in rows if r["kind"] == "B3" or (r["params"].get("attend", "none"), r["ext_load"]) not in sets
            or r["log"] in sets[(r["params"].get("attend", "none"), r["ext_load"])]]


def main():
    d = load(HERE / "results_r5.json.xz")
    rows = common_logs(d["rows"])
    note = d.get("note", "")
    (HERE / "tables_r5.md").write_text(tables(rows, note))
    (HERE / "headline_r5.md").write_text(headline(rows))
    figure_turnaround(rows, HERE / "turnaround_r5.png")
    figure_gantry(rows, HERE / "gantry_r5.png")
    print("wrote tables_r5.md, turnaround_r5.png, gantry_r5.png from", len(rows), "rows")


if __name__ == "__main__":
    main()
