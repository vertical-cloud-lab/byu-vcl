"""Equipment utilization since acquisition, from the per-instrument evidence files.

    python docs/equipment-utilization/compute_utilization.py

Reads  evidence/*.json            one file per instrument (schema in scripts/AGENT_BRIEF.md)
       data/livestreams.csv       every archived broadcast on the two lab YouTube channels
       ../../data/airgradient/    the AirGradient ONE's own record
Writes utilization.csv, daily_log.csv, monitoring.csv, fig_timeline.png, fig_utilization.png
"""
import glob
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
TODAY = pd.Timestamp("2026-12-02")
CATS = ["science", "engineering", "demo"]
# Categorical slots 1-3 of the dataviz reference palette (validated all-pairs, light mode).
COLOR = {"science": "#257de0", "engineering": "#f47230", "demo": "#00b894"}
INK, INK2, GRID, OWNED, CAM = "#191919", "#666666", "#e6e6e6", "#ececec", "#9c9c9c"
# How each evidence file is used. Anything not listed is treated as an instrument.
GROUP = {
    "explosion-proof-vacuum": ("support", "clean-up tool; it has no scientific output of its own"),
    "sem-stub-vacuum-desiccator": ("support", "sample storage; it has no scientific output of its own"),
    "airgradient-powder-enclosure": ("monitoring", "logs continuously, so its uptime is in monitoring.csv"),
    "desktop-lpbf": ("excluded", "does not exist yet: every video of it is a CAD or Unreal render"),
    "induction-furnace": ("excluded", "built in 2019 in another lab and dismantled 2026-06-12; never in the VCL"),
    "caliber": ("shared", "lab software run on the shared BYU Electron Microscopy Facility SEM/EDS; not lab-owned"),
    "drop-tower": ("shared", "Lansmont drop tower in Jeff Hill's SMASH Lab; the lab bought only accessories"),
    "digital-caliper": ("support", "hand tool"),
    "powder-doser-multi-doser-v1": ("excluded", "printed mock-up, never powered"),
    "bambu-s1-scanner": ("excluded", "on order (ME order 13782, 2026-11-28), not delivered yet"),
    "powder-doser-repeat-units": ("excluded", "under construction: no unit has been powered yet"),
}
SHORT = {
    "ot2": "Opentrons OT-2", "opentrons-p20-pipette": "OT-2 P20 pipette", "opentrons-p300-pipette": "OT-2 P300 pipette",
    "ot2-temperature-module": "OT-2 Temperature Module", "opentrons-heater-shaker": "OT-2 Heater-Shaker",
    "color-sensor": "Color sensor (Pico W + AS7341)", "ad-hr-100a-balance": "A&D HR-100A balance",
    "autotrickler-v4": "AutoTrickler V4 (retired Jun)", "powder-doser-d1pr": "Powder doser d1pr (lab-built)",
    "repowder-atomizer": "AMAZEMET rePowder atomizer", "powder-sieves": "Test sieves", "cubxl": "CubXL gantry",
    "vial-stirrer": "CubXL vial stirrer (lab-built)", "ezstat-pro": "EZstat Pro potentiostat (loan)",
    "piper-arm": "AgileX PiPER arm (loan)", "bambu-h2d": "Bambu Lab H2D", "bambu-a1-mini": "Bambu Lab A1 mini #1",
    "bambu-a1-mini-tinkerbell": "Bambu Lab A1 mini #2", "bambu-s1-scanner": "Bambu Lab S1 scanner",
    "drop-tower": "Lansmont drop tower (shared)", "caliber": "BYU EM facility SEM (shared)",
}
LABEL = {"science": "Science (data, samples or specimens produced)",
         "engineering": "Engineering (setup, debugging, fixtures, maintenance)",
         "demo": "Demo, tour or training only"}


def d(x):
    return pd.Timestamp(x) if x else None


def load_evidence():
    recs = []
    for f in sorted(glob.glob(os.path.join(HERE, "evidence", "*.json"))):
        data = json.load(open(f))
        for e in data if isinstance(data, list) else [data]:
            e["_file"] = os.path.basename(f)
            recs.append(e)
    return recs


def summarize(recs):
    rows, days = [], []
    for e in recs:
        purchased = d((e.get("purchased") or {}).get("date"))
        arrived = d((e.get("arrived") or {}).get("date"))
        first = d((e.get("first_operated") or {}).get("date"))
        end = d((e.get("end") or {}).get("date")) or TODAY
        # "Since initial purchase": the earliest of order, arrival and first use. For bought equipment that
        # is the order date when one is on record; for lab-built units it is the first parts order or the
        # first prototype run, whichever came first.
        cands = [(x, k) for x, k in ((purchased, "purchased"), (arrived, "arrived"), (first, "first operated")) if x is not None]
        if not cands:
            continue
        start, start_basis = min(cands, key=lambda t: t[0])
        in_lab = arrived or first or start
        log = pd.DataFrame(e.get("days") or [], columns=["date", "category", "what", "outcome", "evidence", "hours", "confidence"])
        if len(log):
            log["date"] = pd.to_datetime(log["date"])
            log["rank"] = log["category"].map({c: i for i, c in enumerate(CATS)}).fillna(9)
            # one category per instrument-day: the highest (science > engineering > demo)
            log = log.sort_values(["date", "rank"]).drop_duplicates("date")
            for _, r in log.iterrows():
                days.append(dict(slug=e["slug"], instrument=e["instrument"], date=r["date"].date(), category=r["category"],
                                 what=r["what"], outcome=r.get("outcome"), hours=r.get("hours"), confidence=r.get("confidence"),
                                 evidence=" ".join(r["evidence"]) if isinstance(r["evidence"], list) else r["evidence"]))
        win = log[(log.date >= start) & (log.date <= end)] if len(log) else log
        owned = (end - start).days + 1
        in_lab_days = (end - in_lab).days + 1
        since_first = (end - first).days + 1 if first is not None else None
        wd = pd.bdate_range(start, end).size
        n = {c: int((win.category == c).sum()) if len(win) else 0 for c in CATS}
        sci_wd = int(((win.category == "science") & (win.date.dt.day_of_week < 5)).sum()) if len(win) else 0
        hrs = pd.to_numeric(win.get("hours"), errors="coerce") if len(win) else pd.Series(dtype=float)
        sci_hours = hrs[win.category == "science"].sum() if len(win) else 0
        group, why = GROUP.get(e["slug"], ("instrument", ""))
        rows.append(dict(
            slug=e["slug"], group=group, group_note=why, name=SHORT.get(e["slug"], e["instrument"][:34]), instrument=e["instrument"], category=e.get("category"), ownership=e.get("ownership"),
            purchased=purchased.date() if purchased else None, arrived=arrived.date() if arrived else None,
            first_operated=first.date() if first else None, end=end.date() if end != TODAY else None,
            start_basis=start_basis, days_owned=owned, days_in_lab=in_lab_days, weekdays_owned=wd,
            science_days=n["science"], engineering_days=n["engineering"], demo_days=n["demo"],
            active_days=sum(n.values()),
            util_science=n["science"] / owned, util_science_in_lab=n["science"] / max(in_lab_days, 1),
            util_science_weekdays=sci_wd / max(wd, 1), util_any=sum(n.values()) / owned,
            days_since_first_use=since_first,
            util_science_since_first_use=(n["science"] / since_first) if since_first else None,
            idle_before_first_use=(first - start).days if first is not None else None,
            science_hours_logged=round(float(sci_hours), 1) if sci_hours else None,
            last_science=win[win.category == "science"].date.max().date() if n["science"] else None,
            first_science=win[win.category == "science"].date.min().date() if n["science"] else None,
            _start=start, _end=end, _log=log))
    return rows, pd.DataFrame(days)


def monitoring():
    """Uptime of the always-on monitoring equipment: stream cameras and the AirGradient."""
    out = []
    L = pd.read_csv(os.path.join(HERE, "data", "livestreams.csv"), parse_dates=["start", "end"])
    L = L[L.cam.notna()]
    L["cam"] = L.cam.replace({"PiCam": "picam-d1pr"})
    L["workflow"] = L.workflow.str.lower().replace({"ot-2": "OT-2", "ot2 overhead": "OT-2"})
    for (cam, wf), g in L.groupby(["cam", "workflow"]):
        first, last = g.start.min(), g.end.max()
        span = (last - first).total_seconds() / 3600
        out.append(dict(device=cam, what=f"livestream camera, workflow '{wf}'", first=first.date(),
                        last=last.date(), broadcasts=len(g), hours_recorded=round(g.hours.sum(), 1),
                        span_hours=round(span, 1), uptime=g.hours.sum() / span if span else None))
    ag = os.path.join(REPO, "data", "airgradient", "CB-154")
    if os.path.isdir(ag):
        hours = set()
        for res in ("hourly", "5min"):
            for f in glob.glob(os.path.join(ag, res, "*.csv")):
                hours |= set(pd.to_datetime(pd.read_csv(f).timestamp, utc=True).dt.floor("h"))
        first, last = min(hours), max(hours)
        span = (last - first).total_seconds() / 3600 + 1
        out.append(dict(device="AirGradient ONE (CB 154)", what="air-quality monitor, one reading a minute",
                        first=first.date(), last=last.date(), broadcasts=None, hours_recorded=len(hours),
                        span_hours=round(span), uptime=len(hours) / span))
    return pd.DataFrame(out), L


def fig_timeline(rows, L, path):
    rows = sorted(rows, key=lambda r: r["_start"])
    cams = {"ot2": ["picam-ot2/OT-2", "hqcam-ot2-lid"], "repowder-atomizer": ["picam-ot2/atomizer"],
            "piper-arm": ["picam"]}
    fig_h = 0.42 * len(rows) + 1.6
    fig, ax = plt.subplots(figsize=(12, fig_h), dpi=150)
    for i, r in enumerate(rows):
        y = len(rows) - 1 - i
        ax.barh(y, (r["_end"] - r["_start"]).days + 1, left=r["_start"], height=0.56, color=OWNED, edgecolor="none", zorder=1)
        log = r["_log"]
        for c in CATS[::-1]:
            dd = log[log.category == c].date if len(log) else []
            if len(dd):
                ax.vlines(list(dd), y - 0.26, y + 0.26, color=COLOR[c], linewidth=1.6, zorder=3 if c == "science" else 2)
        # livestream camera coverage as a thin line under the row
        key = r["slug"]
        sel = None
        if key.startswith("powder-doser"):
            sel = L[(L.cam == "picam-d1pr") & L.workflow.isin(["powder doser", "d1pr"])]
        elif key in cams:
            parts = cams[key]
            sel = L[L.apply(lambda x: any((x.cam == p.split("/")[0]) and (len(p.split("/")) == 1 or x.workflow.lower() == p.split("/")[1].lower()) for p in parts), axis=1)]
        if sel is not None and len(sel):
            for _, s in sel.iterrows():
                ax.plot([s.start.tz_convert(None), s.end.tz_convert(None)], [y - 0.36, y - 0.36], color=CAM, linewidth=1.2, solid_capstyle="butt", zorder=1)
        ax.text(TODAY + pd.Timedelta(days=4), y, f"{r['science_days']} science / {r['days_owned']} d  ({100 * r['util_science']:.1f}%)",
                va="center", ha="left", fontsize=8, color=INK)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r["name"] for r in rows][::-1], fontsize=8.5, color=INK)
    x0 = min(pd.Timestamp("2026-01-01"), min(r["_start"] for r in rows).to_period("M").to_timestamp())
    ax.set_xlim(x0, TODAY + pd.Timedelta(days=3))
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b\n%Y") if x0.year < 2026 else mdates.DateFormatter("%b"))
    ax.tick_params(axis="x", colors=INK2, labelsize=8.5)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)
    for s in ax.spines.values():
        s.set_visible(False)
    handles = [plt.Line2D([], [], color=COLOR[c], linewidth=3, label=LABEL[c]) for c in CATS]
    handles += [plt.Rectangle((0, 0), 1, 1, color=OWNED, label="Owned (from first purchase, arrival or use)"),
                plt.Line2D([], [], color=CAM, linewidth=1.5, label="Livestream camera on")]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=3, frameon=False, fontsize=8, labelcolor=INK)
    ax.set_title("Documented days of use per instrument (one tick per day)", loc="left", fontsize=11, color=INK, pad=38)
    fig.text(0.01, 0.005, "Sources: all issues, PRs, comments and commits in the vertical-cloud-lab org; both lab YouTube channels; "
             "CubOS database and A1 mini storage. Undocumented use is not counted.", fontsize=7, color=INK2)
    fig.subplots_adjust(left=0.19, right=0.86, top=1 - 0.95 / fig_h, bottom=0.45 / fig_h + 0.02)
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def fig_utilization(rows, path):
    rows = sorted(rows, key=lambda r: (r["util_science"], r["util_any"]))
    fig_h = 0.36 * len(rows) + 1.4
    fig, ax = plt.subplots(figsize=(10, fig_h), dpi=150)
    for y, r in enumerate(rows):
        left = 0.0
        for c in CATS:
            w = 100 * r[f"{c}_days"] / r["days_owned"]
            if w > 0:
                ax.barh(y, w, left=left, height=0.6, color=COLOR[c], edgecolor="white", linewidth=1.0, zorder=2)
            left += w
        ax.text(left + 0.6, y, f"{100 * r['util_science']:.1f}% science  ·  {100 * r['util_any']:.1f}% any use",
                va="center", fontsize=8, color=INK)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r["name"] for r in rows], fontsize=8.5, color=INK)
    ax.set_ylim(-0.7, len(rows) - 0.4)
    ax.set_xlabel("Share of days owned (first purchase, arrival or use to 2 Dec 2026, or until retired)", fontsize=8.5, color=INK2)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    xmax = max(100 * r["util_any"] for r in rows)
    ax.set_xlim(0, min(100, xmax * 1.45 + 5))
    ax.tick_params(axis="x", colors=INK2, labelsize=8)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)
    for s in ax.spines.values():
        s.set_visible(False)
    handles = [plt.Rectangle((0, 0), 1, 1, color=COLOR[c], label=LABEL[c]) for c in CATS]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.4, 1.0), ncol=2, frameon=False, fontsize=8, labelcolor=INK)
    ax.set_title("Utilization: documented days of use per day owned", loc="left", fontsize=11, color=INK, pad=34)
    fig.subplots_adjust(left=0.24, right=0.97, top=1 - 0.85 / fig_h, bottom=0.55 / fig_h)
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def pct(x):
    return f"{100 * x:.1f}%"


def write_results(rows, mon, path):
    """RESULTS.md: the tables, generated so that they always match the CSVs."""
    R = pd.DataFrame(rows)
    out = ["# Equipment utilization: results", "",
           "Generated by `compute_utilization.py` from `evidence/*.json`; do not edit by hand. Method and caveats are in",
           "[README.md](README.md). A day counts once per instrument, under its highest category (science > engineering > demo).", ""]
    inst = R[R.group == "instrument"].sort_values(["util_science", "util_any"], ascending=False)
    out += ["## Lab equipment (bought, built or on loan)", "",
            "| Equipment | Since (basis) | Days owned | Science days | Engineering days | Demo days | Science utilization | Any use | Science since first use | Last science day |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |"]
    for _, r in inst.iterrows():
        out.append(f"| {r['name']} | {r['_start'].date()} ({r.start_basis}) | {r.days_owned} | {r.science_days} | {r.engineering_days} | "
                   f"{r.demo_days} | **{pct(r.util_science)}** | {pct(r.util_any)} | "
                   f"{pct(r.util_science_since_first_use) + ' (from ' + str(r.first_operated) + ')' if pd.notna(r.util_science_since_first_use) else 'never used'} | {r.last_science or '-'} |")
    tot = inst[["days_owned", "science_days", "engineering_days", "demo_days"]].sum()
    out += [f"| **All {len(inst)}** | | {tot.days_owned} | {tot.science_days} | {tot.engineering_days} | {tot.demo_days} | "
            f"**{pct(tot.science_days / tot.days_owned)}** | {pct((tot.science_days + tot.engineering_days + tot.demo_days) / tot.days_owned)} | | |", ""]
    sh = R[R.group == "shared"]
    if len(sh):
        out += ["## Shared instruments the lab uses but does not own", "",
                "| Instrument | Lab's first use | Science days | Engineering days | Demo days | Note |", "| --- | --- | ---: | ---: | ---: | --- |"]
        for _, r in sh.iterrows():
            out.append(f"| {r['name']} | {r['_start'].date()} | {r.science_days} | {r.engineering_days} | {r.demo_days} | {r.group_note} |")
        out.append("")
    out += ["## Monitoring equipment (always on)", "", "| Device | What | First | Last | Broadcasts | Hours recorded | Uptime |",
            "| --- | --- | --- | --- | ---: | ---: | ---: |"]
    for _, m in mon.iterrows():
        b = "" if pd.isna(m.broadcasts) else int(m.broadcasts)
        out.append(f"| {m.device} | {m.what} | {m.first} | {m['last']} | {b} | {m.hours_recorded:,.0f} | {pct(m.uptime)} |")
    out.append("")
    other = R[R.group.isin(["support", "excluded", "monitoring"])]
    out += ["## Not in the utilization figures", "", "| Item | Group | Days logged (sci / eng / demo) | Why |", "| --- | --- | --- | --- |"]
    for _, r in other.iterrows():
        out.append(f"| {r['name']} | {r.group} | {r.science_days} / {r.engineering_days} / {r.demo_days} | {r.group_note} |")
    open(path, "w").write("\n".join(out) + "\n")


def main():
    recs = load_evidence()
    rows, days = summarize(recs)
    mon, L = monitoring()
    cols = [k for k in rows[0] if not k.startswith("_")] if rows else []
    pd.DataFrame(rows)[cols].sort_values(["group", "util_science"], ascending=[False, False]).to_csv(os.path.join(HERE, "utilization.csv"), index=False, float_format="%.4f")
    if len(days):
        days.sort_values(["slug", "date"]).to_csv(os.path.join(HERE, "daily_log.csv"), index=False)
    mon.to_csv(os.path.join(HERE, "monitoring.csv"), index=False, float_format="%.4f")
    inst = [r for r in rows if r["group"] == "instrument"]
    fig_timeline(inst, L, os.path.join(HERE, "fig_timeline.png"))
    fig_utilization(inst, os.path.join(HERE, "fig_utilization.png"))
    write_results(rows, mon, os.path.join(HERE, "RESULTS.md"))
    show = pd.DataFrame(rows)[cols].sort_values("util_science", ascending=False)
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(show[["slug", "group", "start_basis", "purchased", "arrived", "days_owned", "science_days", "engineering_days", "demo_days", "util_science", "util_any"]].to_string(index=False))
        print(mon.to_string(index=False))


if __name__ == "__main__":
    main()
