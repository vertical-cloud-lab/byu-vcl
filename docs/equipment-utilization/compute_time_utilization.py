"""Equipment utilization in hours, inside business hours and over the whole week, and weighted by cost.

    python docs/equipment-utilization/compute_time_utilization.py

Reads  evidence/*.json               the documented instrument-days (via compute_utilization.py)
       data/record_times.csv         when each cited record was posted, and video lengths (scripts/labeled_metadata.py times)
       data/cubos_campaigns.csv      the CubXL's own protocol log
       costs.csv                     acquisition cost of each instrument and where the number comes from
Writes sessions.csv, time_utilization.csv, RESULTS_time.md, fig_time_utilization.png, fig_hour_of_week.png, fig_cost.png

Each documented instrument-day becomes one session in clock time (America/Denver):
  length    the hours logged in the evidence; else the instrument's median logged hours for that category (needs 3+
            logged days), else the median over all instruments for the category. Never shorter than the cited footage
            of that day (uploaded videos) or the CubOS protocol time, never longer than 24 h.
  placement a start time written in the record ("started ~21:00", "from 14:36") if there is one; else the session
            ends at the last record posted that day (reports follow the work; up to 03:00 the next morning counts);
            else, with no same-day record, it starts at 10:00. The alternative, starting at the first same-day record,
            is reported as the other end of the business-hours range.
Sessions of one instrument are merged where they overlap, so no hour counts twice.

Business hours are Monday to Friday, 09:00 to 17:00 lab time, holidays included.
"""
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import compute_utilization as cu

HERE = cu.HERE
TZ = "America/Denver"
BH_START, BH_END = 9, 17
SCI, OTHER = cu.COLOR["science"], cu.COLOR["engineering"]
INK, INK2, GRID = cu.INK, cu.INK2, cu.GRID
START_RE = re.compile(r"(?:start(?:ed|s|ing)?|from|began|begun|beginning)\s*(?:at\s*|around\s*|~\s*|about\s*)*(\d{1,2}):(\d{2})", re.I)


def merge(iv):
    """Union of (start, end) intervals."""
    out = []
    for s, e in sorted(iv):
        if out and s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return [tuple(x) for x in out]


def clip(iv, lo, hi):
    return [(max(s, lo), min(e, hi)) for s, e in iv if min(e, hi) > max(s, lo)]


def hours(iv):
    return sum((e - s).total_seconds() for s, e in iv) / 3600


def bh_hours(iv):
    tot = 0.0
    for s, e in iv:
        day = s.normalize()
        while day < e:
            if day.day_of_week < 5:
                a, b = max(s, day + pd.Timedelta(hours=BH_START)), min(e, day + pd.Timedelta(hours=BH_END))
                if b > a:
                    tot += (b - a).total_seconds() / 3600
            day += pd.Timedelta(days=1)
    return tot


def week_grid(iv, grid):
    """Add each interval's hours to a 7 x 24 hour-of-week grid."""
    for s, e in iv:
        h = s.floor("h")
        while h < e:
            a, b = max(s, h), min(e, h + pd.Timedelta(hours=1))
            grid[h.day_of_week, h.hour] += (b - a).total_seconds() / 3600
            h += pd.Timedelta(hours=1)


def load_costs():
    p = os.path.join(HERE, "costs.csv")
    return pd.read_csv(p).set_index("slug") if os.path.exists(p) else pd.DataFrame()


def sessions(rows, days, override=None):
    rt = pd.read_csv(os.path.join(HERE, "data", "record_times.csv"))
    rt["t"] = pd.to_datetime(rt.created_utc, utc=True, format="mixed").dt.tz_convert(TZ).dt.tz_localize(None)
    rt = rt.set_index("link")
    cub = pd.read_csv(os.path.join(HERE, "data", "cubos_campaigns.csv"))
    cub_h = cub.groupby("local_date").duration_s.sum() / 3600
    atom = pd.read_csv(os.path.join(HERE, "data", "atomizer_run_videos.csv"))
    atom_h = atom.groupby("run_date").duration_h.sum()
    group = {r["slug"]: r["group"] for r in rows}
    days = days[days.slug.map(group).isin(["instrument", "shared"])].copy()
    days["date"] = pd.to_datetime(days.date)
    days["hours"] = pd.to_numeric(days.hours, errors="coerce")
    logged = days[days.hours.notna() & (days.hours > 0)]
    inst = logged[logged.slug.map(group) == "instrument"]
    cat_med = inst.groupby("category").hours.median()
    own = logged.groupby(["slug", "category"]).hours.agg(["median", "size"])
    out = []
    for _, d in days.iterrows():
        D = d.date
        links = str(d.evidence or "").split()
        ts, video = [], 0.0
        for u in links:
            if u not in rt.index:
                continue
            r = rt.loc[u]
            r = r.iloc[0] if isinstance(r, pd.DataFrame) else r
            if r.kind == "upload" and pd.notna(r.duration_h):
                video += float(r.duration_h)
            if pd.notna(r.t) and r.kind != "livestream archive" and D <= r.t < D + pd.Timedelta(hours=27):
                ts.append(r.t)
        if pd.notna(d.hours) and d.hours > 0:
            dur, basis = float(d.hours), "logged"
        elif (d.slug, d.category) in own.index:
            dur, basis = float(own.loc[(d.slug, d.category), "median"]), "imputed (this instrument's median)"
        else:
            dur, basis = float(cat_med.get(d.category, 1.0)), "imputed (all instruments' median)"
        if d.slug == "repowder-atomizer":
            video = max(video, float(atom_h.get(str(D.date()), 0.0)))
        if video > dur:
            dur, basis = video, "video length"
        if d.slug == "cubxl" and cub_h.get(str(D.date()), 0) > dur:
            dur, basis = float(cub_h[str(D.date())]), "device log"
        if override and (d.slug, d.category) in override:
            dur, basis = override[(d.slug, d.category)], "sensitivity override"
        dur = min(dur, 24.0)
        m = START_RE.search(str(d.what or ""))
        H = pd.Timedelta(hours=dur)
        at = lambda h: D + pd.Timedelta(hours=h)
        if m and int(m.group(1)) < 24:
            s0 = D + pd.Timedelta(hours=int(m.group(1)), minutes=int(m.group(2)))
            prim = lo = hi = (s0, s0 + H)
            place = "start time in the record"
        elif ts:
            # Primary: the session ends at the day's last record. Bounds: that, or starting at the first record.
            prim, other = (max(ts) - H, max(ts)), (min(ts), min(ts) + H)
            lo, hi = sorted([prim, other], key=lambda iv: bh_hours([iv]))
            place = "ends at the last same-day record"
        else:
            # Primary: a 10:00 start. Bounds: a 17:00 start (least business time) or a 09:00 start (most).
            prim, lo, hi = (at(10), at(10) + H), (at(17), at(17) + H), (at(9), at(9) + H)
            place = "assumed 10:00 start (no same-day record)"
        out.append(dict(slug=d.slug, instrument=d.instrument, date=D.date(), category=d.category, hours=round(dur, 3),
                        hours_basis=basis, start_local=prim[0], end_local=prim[1], placement=place,
                        lo_start_local=lo[0], lo_end_local=lo[1], hi_start_local=hi[0], hi_end_local=hi[1],
                        same_day_records=len(ts), video_h=round(video, 3), bh_hours=round(bh_hours([prim]), 3), what=d.what))
    return pd.DataFrame(out)


def per_instrument(rows, S, costs):
    res, grids = [], {"science": np.zeros((7, 24)), "any": np.zeros((7, 24))}
    for r in rows:
        if r["group"] not in ("instrument", "shared"):
            continue
        lo, hi = r["_start"], r["_end"] + pd.Timedelta(days=1)
        s = S[S.slug == r["slug"]]
        x = dict(slug=r["slug"], group=r["group"], name=r["name"], start=r["_start"].date(), end=r["_end"].date(),
                 days_owned=r["days_owned"], hours_owned=24 * r["days_owned"], bh_owned=8 * r["weekdays_owned"])
        for key, sel in (("science", s.category == "science"), ("any", s.category.notna())):
            ss = s[sel]
            iv = clip(merge(zip(ss.start_local, ss.end_local)), lo, hi)
            x[f"{key}_hours"] = hours(iv)
            x[f"{key}_bh_hours"] = bh_hours(iv)
            x[f"{key}_util_week"] = x[f"{key}_hours"] / x["hours_owned"]
            x[f"{key}_util_bh"] = x[f"{key}_bh_hours"] / max(x["bh_owned"], 1)
            for v in ("lo", "hi"):
                ivv = clip(merge(zip(ss[f"{v}_start_local"], ss[f"{v}_end_local"])), lo, hi)
                x[f"{key}_bh_hours_{v}"] = bh_hours(ivv)
                x[f"{key}_util_bh_{v}"] = x[f"{key}_bh_hours_{v}"] / max(x["bh_owned"], 1)
            if r["group"] == "instrument":
                week_grid(iv, grids[key])
        sci = s[s.category == "science"]
        x["science_days"] = len(sci)
        x["science_hours_logged_share"] = (sci.hours_basis.isin(["logged", "video length", "device log"]) * sci.hours).sum() / sci.hours.sum() if len(sci) else None
        x["science_hours_placed_share"] = ((~sci.placement.str.startswith("assumed")) * sci.hours).sum() / sci.hours.sum() if len(sci) else None
        if r["slug"] in costs.index:
            c = costs.loc[r["slug"]]
            x.update(cost_usd=float(c.cost_usd), cost_basis=c.basis)
            x["usd_per_science_hour"] = x["cost_usd"] / x["science_hours"] if x["science_hours"] else None
        res.append(x)
    return pd.DataFrame(res), grids


def totals(T):
    """Pooled lab figures, and the cost-weighted ones."""
    L = T[T.group == "instrument"]
    t = dict(n=len(L), hours_owned=L.hours_owned.sum(), bh_owned=L.bh_owned.sum())
    for k in ("science", "any"):
        t[f"{k}_hours"] = L[f"{k}_hours"].sum()
        t[f"{k}_util_week"] = L[f"{k}_hours"].sum() / t["hours_owned"]
        t[f"{k}_util_bh"] = L[f"{k}_bh_hours"].sum() / t["bh_owned"]
        for v in ("lo", "hi"):
            t[f"{k}_util_bh_{v}"] = L[f"{k}_bh_hours_{v}"].sum() / t["bh_owned"]
        t[f"{k}_mean_week"] = L[f"{k}_util_week"].mean()
        t[f"{k}_mean_bh"] = L[f"{k}_util_bh"].mean()
        if "cost_usd" in L and L.cost_usd.notna().all():
            c = L.cost_usd
            t["cost_total"] = c.sum()
            # Utilization weighted by cost: sum(c_i * u_i) / sum(c_i).
            t[f"{k}_cw_week"] = (c * L[f"{k}_util_week"]).sum() / c.sum()
            t[f"{k}_cw_bh"] = (c * L[f"{k}_util_bh"]).sum() / c.sum()
            for v in ("lo", "hi"):
                t[f"{k}_cw_bh_{v}"] = (c * L[f"{k}_util_bh_{v}"]).sum() / c.sum()
            # Weighted by cost and by time owned: dollar-hours of use per dollar-hour owned.
            t[f"{k}_cwt_week"] = (c * L[f"{k}_hours"]).sum() / (c * L.hours_owned).sum()
            t[f"{k}_cwt_bh"] = (c * L[f"{k}_bh_hours"]).sum() / (c * L.bh_owned).sum()
    return t


def pct(x, nd=1):
    return "–" if x is None or pd.isna(x) else f"{100 * x:.{nd}f}%"


def money(x):
    if x is None or pd.isna(x):
        return "–"
    return f"${x / 1000:,.1f}k" if x >= 1000 else f"${x:,.0f}"


def fig_time(T, path):
    L = T[T.group == "instrument"].sort_values(["science_util_week", "any_util_week"]).reset_index(drop=True)
    n = len(L)
    fig_h = 0.36 * n + 1.7
    fig, axes = plt.subplots(1, 2, figsize=(12.5, fig_h), dpi=150, sharey=True)
    panels = [("bh", "Business hours (Mon–Fri 9–5)", "Share of business hours owned"),
              ("week", "Whole week (24/7)", "Share of all hours owned")]
    for ax, (key, title, xl) in zip(axes, panels):
        sci = 100 * L[f"science_util_{key}"]
        oth = 100 * (L[f"any_util_{key}"] - L[f"science_util_{key}"]).clip(lower=0)
        ax.barh(range(n), sci, height=0.62, color=SCI, zorder=2, label="Science")
        ax.barh(range(n), oth, left=sci, height=0.62, color=OTHER, edgecolor="white", linewidth=1.0, zorder=2,
                label="Other use (setup, debugging, fixtures, demos)")
        xmax = float((sci + oth).max())
        for y in range(n):
            ax.text(sci[y] + oth[y] + xmax * 0.015, y, f"{sci[y]:.1f}% · {sci[y] + oth[y]:.1f}%", va="center", fontsize=7.5, color=INK)
        ax.set_xlim(0, xmax * 1.32)
        ax.set_title(title, loc="left", fontsize=10, color=INK)
        ax.set_xlabel(xl, fontsize=8.5, color=INK2)
        ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
        ax.tick_params(axis="x", colors=INK2, labelsize=8)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)
        for s in ax.spines.values():
            s.set_visible(False)
    labels = [f"{r['name']}  {money(r.get('cost_usd'))}" if "cost_usd" in L else r["name"] for _, r in L.iterrows()]
    axes[0].set_yticks(range(n))
    axes[0].set_yticklabels(labels, fontsize=8.5, color=INK)
    axes[0].set_ylim(-0.7, n - 0.4)
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper left", bbox_to_anchor=(0.01, 1 - 0.32 / fig_h), ncol=2, frameon=False, fontsize=8.5, labelcolor=INK)
    fig.suptitle("Hours of documented use per hour owned (labels: science · any use; cost after the name)", x=0.01, ha="left",
                 y=1 - 0.08 / fig_h, fontsize=11, color=INK)
    fig.subplots_adjust(left=0.24, right=0.98, wspace=0.08, top=1 - 0.95 / fig_h, bottom=0.6 / fig_h)
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def fig_week(grids, weeks, path):
    from matplotlib.colors import LinearSegmentedColormap
    ramp = ["#ffffff", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
    cmap = LinearSegmentedColormap.from_list("blue", ramp)
    fig, axes = plt.subplots(2, 1, figsize=(11, 6.4), dpi=150)
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    for ax, (key, title) in zip(axes, [("science", "Science"), ("any", "All documented use")]):
        g = grids[key]
        tot = g.sum()
        share_bh = g[:5, BH_START:BH_END].sum() / tot if tot else 0
        im = ax.imshow(100 * g / tot, cmap=cmap, aspect="auto", vmin=0, interpolation="nearest")
        ax.add_patch(plt.Rectangle((BH_START - 0.5, -0.5), BH_END - BH_START, 5, fill=False, edgecolor=INK, linewidth=1.4))
        ax.set_yticks(range(7))
        ax.set_yticklabels(days, fontsize=8.5, color=INK)
        ax.set_xticks(range(0, 24, 2))
        ax.set_xticklabels([f"{h:02d}:00" for h in range(0, 24, 2)], fontsize=8, color=INK2)
        ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_title(f"{title}: {tot:,.0f} instrument-hours, {100 * share_bh:.0f}% of them inside Mon–Fri 9–5 (outlined)",
                     loc="left", fontsize=10, color=INK)
        cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.01)
        cb.set_label("% of hours", fontsize=8, color=INK2)
        cb.ax.tick_params(labelsize=7.5, colors=INK2)
        cb.outline.set_visible(False)
    fig.suptitle("When the lab's equipment was in use, by hour of the week (lab time, all instruments pooled)", x=0.01, ha="left",
                 fontsize=11, color=INK)
    fig.text(0.01, 0.01, "Each documented instrument-day is one session: logged or imputed length, ending at the day's last record "
             "unless a start time was written down.\nDays with no same-day record start at 10:00 by assumption, which is why "
             "the 10:00 column stands out.", fontsize=7, color=INK2)
    fig.subplots_adjust(left=0.06, right=0.95, top=0.9, bottom=0.1, hspace=0.42)
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def fig_cost(T, t, path):
    L = T[(T.group == "instrument") & T.cost_usd.notna()].sort_values("cost_usd").reset_index(drop=True)
    n = len(L)
    cost_share = 100 * L.cost_usd / L.cost_usd.sum()
    hour_share = 100 * L.science_hours / L.science_hours.sum()
    fig_h = 0.4 * n + 1.9
    fig, ax = plt.subplots(figsize=(11, fig_h), dpi=150)
    y = np.arange(n)
    ax.barh(y + 0.19, cost_share, height=0.36, color="#9c9c9c", zorder=2, label="Share of the lab's equipment cost")
    ax.barh(y - 0.19, hour_share, height=0.36, color=SCI, zorder=2, label="Share of the lab's science hours")
    xmax = float(max(cost_share.max(), hour_share.max()))
    for i in range(n):
        ax.text(cost_share[i] + xmax * 0.01, i + 0.19, f"{cost_share[i]:.1f}%  ({money(L.cost_usd[i])}, {L.cost_basis[i]})",
                va="center", fontsize=7, color=INK2)
        ax.text(hour_share[i] + xmax * 0.01, i - 0.19, f"{hour_share[i]:.1f}%  ({L.science_hours[i]:,.0f} h)", va="center", fontsize=7, color=INK)
    ax.set_yticks(y)
    ax.set_yticklabels(L.name, fontsize=8.5, color=INK)
    ax.set_ylim(-0.7, n - 0.3)
    ax.set_xlim(0, min(125, xmax * 1.45))
    ax.set_xticks([v for v in range(0, 101, 20) if v <= xmax * 1.45])
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax.tick_params(axis="x", colors=INK2, labelsize=8)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.legend(loc="lower right", frameon=False, fontsize=8.5, labelcolor=INK)
    ax.set_title("Where the equipment money is, and where the science hours are", loc="left", fontsize=11, color=INK, pad=22)
    ax.text(0, 1.0, f"Cost-weighted science utilization: {pct(t.get('science_cw_bh'))} of business hours, "
            f"{pct(t.get('science_cw_week'))} of the whole week. Total cost ${t.get('cost_total', 0) / 1000:,.0f}k.",
            transform=ax.transAxes, fontsize=8.5, color=INK2, va="bottom")
    fig.subplots_adjust(left=0.24, right=0.98, top=1 - 0.7 / fig_h, bottom=0.35 / fig_h)
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def write_md(T, t, S, path, sens=None):
    L = T[T.group == "instrument"].sort_values("science_util_bh", ascending=False)
    has_cost = "cost_usd" in L and L.cost_usd.notna().all()
    o = ["# Equipment utilization in hours, and weighted by cost", "",
         "Generated by `compute_time_utilization.py`; do not edit by hand. Method and caveats are in [README.md](README.md).",
         "Business hours are Mon–Fri 09:00–17:00 lab time. The range after a business-hours figure moves each session within",
         "what its records allow: start at the day's first record instead of ending at its last, or, with no same-day record,",
         "start at 17:00 or 09:00 instead of 10:00. Whole-week figures do not depend on placement.", "",
         "## Lab equipment", "",
         "| Equipment | Cost (basis) | Hours owned | Science hours | **Science, business hours** | **Science, whole week** | Any use, business hours | Any use, whole week | Science hours logged | $ per science hour |",
         "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for _, r in L.iterrows():
        c = f"{money(r.cost_usd)} ({r.cost_basis})" if has_cost else "–"
        o.append(f"| {r['name']} | {c} | {r.hours_owned:,} | {r.science_hours:,.1f} | **{pct(r.science_util_bh, 2)}** "
                 f"({pct(r.science_util_bh_lo, 2)}–{pct(r.science_util_bh_hi, 2)}) | **{pct(r.science_util_week, 2)}** | {pct(r.any_util_bh, 2)} | "
                 f"{pct(r.any_util_week, 2)} | {pct(r.science_hours_logged_share, 0) if r.science_days else '–'} | "
                 f"{money(r.get('usd_per_science_hour')) if has_cost else '–'} |")
    o += [f"| **All {t['n']}, pooled** | {money(t.get('cost_total'))} | {t['hours_owned']:,} | {t['science_hours']:,.0f} | "
          f"**{pct(t['science_util_bh'], 2)}** ({pct(t['science_util_bh_lo'], 2)}–{pct(t['science_util_bh_hi'], 2)}) | **{pct(t['science_util_week'], 2)}** | "
          f"{pct(t['any_util_bh'], 2)} | {pct(t['any_util_week'], 2)} | | |"]
    if has_cost:
        o += [f"| **All {t['n']}, weighted by cost** | | | | **{pct(t['science_cw_bh'], 2)}** ({pct(t['science_cw_bh_lo'], 2)}–{pct(t['science_cw_bh_hi'], 2)}) | "
              f"**{pct(t['science_cw_week'], 2)}** | {pct(t['any_cw_bh'], 2)} | {pct(t['any_cw_week'], 2)} | | |",
              f"| All {t['n']}, weighted by cost × time owned | | | | {pct(t['science_cwt_bh'], 2)} | {pct(t['science_cwt_week'], 2)} | "
              f"{pct(t['any_cwt_bh'], 2)} | {pct(t['any_cwt_week'], 2)} | | |"]
    o += [f"| All {t['n']}, unweighted mean | | | | {pct(t['science_mean_bh'], 2)} | {pct(t['science_mean_week'], 2)} | "
          f"{pct(t['any_mean_bh'], 2)} | {pct(t['any_mean_week'], 2)} | | |", ""]
    if sens:
        ts, label = sens
        o += [f"**Sensitivity: {label}.** The atomizer is {100 * L.set_index('slug').cost_usd.get('repowder-atomizer', 0) / t['cost_total']:.0f}% "
              f"of the cost, so this moves the cost-weighted science figures to **{pct(ts['science_cw_bh'], 2)}** of business hours "
              f"and **{pct(ts['science_cw_week'], 2)}** of the week (pooled, unweighted: {pct(ts['science_util_bh'], 2)} and "
              f"{pct(ts['science_util_week'], 2)}).", ""] if has_cost else []
    sh = T[T.group == "shared"]
    if len(sh):
        o += ["## Shared instruments (not lab-owned; hours from the lab's first use)", "",
              "| Instrument | Science hours | Science, business hours | Science, whole week |", "| --- | ---: | ---: | ---: |"]
        for _, r in sh.iterrows():
            o.append(f"| {r['name']} | {r.science_hours:,.1f} | {pct(r.science_util_bh, 2)} | {pct(r.science_util_week, 2)} |")
        o.append("")
    lab = S[S.slug.isin(L.slug)]
    o += ["## Where the session lengths and times come from", "", "| Session length from | Sessions | Hours |", "| --- | ---: | ---: |"]
    for b, g in lab.groupby("hours_basis"):
        o.append(f"| {b} | {len(g)} | {g.hours.sum():,.0f} |")
    o += ["", "| Placed in the day by | Sessions | Hours |", "| --- | ---: | ---: |"]
    for b, g in lab.groupby("placement"):
        o.append(f"| {b} | {len(g)} | {g.hours.sum():,.0f} |")
    open(path, "w").write("\n".join(o) + "\n")


def main():
    rows, days = cu.summarize(cu.load_evidence())
    costs = load_costs()
    S = sessions(rows, days)
    T, grids = per_instrument(rows, S, costs)
    t = totals(T)
    S.sort_values(["slug", "date"]).to_csv(os.path.join(HERE, "sessions.csv"), index=False, float_format="%.3f")
    T.sort_values(["group", "science_util_week"], ascending=[True, False]).to_csv(
        os.path.join(HERE, "time_utilization.csv"), index=False, float_format="%.5f")
    # Sensitivity: the PI's planning figure of about 6 h per atomizer run (byu-vcl#107) instead of logged/footage lengths.
    S6 = sessions(rows, days, override={("repowder-atomizer", "science"): 6.0})
    T6, _ = per_instrument(rows, S6, costs)
    t6 = totals(T6)
    write_md(T, t, S, os.path.join(HERE, "RESULTS_time.md"), sens=(t6, "every atomizer run occupying it for 6 h, the planning figure in byu-vcl#107"))
    fig_time(T, os.path.join(HERE, "fig_time_utilization.png"))
    fig_week(grids, None, os.path.join(HERE, "fig_hour_of_week.png"))
    if "cost_usd" in T and T[T.group == "instrument"].cost_usd.notna().all():
        fig_cost(T, t, os.path.join(HERE, "fig_cost.png"))
    with pd.option_context("display.width", 250, "display.max_columns", 40):
        print(T[["slug", "group", "hours_owned", "science_hours", "science_util_bh", "science_util_bh_lo", "science_util_bh_hi", "science_util_week",
                 "any_hours", "any_util_bh", "any_util_week", "science_hours_logged_share"]].round(4).to_string(index=False))
    for k, v in t.items():
        print(k, round(v, 5) if isinstance(v, float) else v)
    print("6 h atomizer:", {k: round(v, 5) for k, v in t6.items() if "science" in k and isinstance(v, float)})


if __name__ == "__main__":
    main()
