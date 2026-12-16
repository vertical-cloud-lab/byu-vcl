"""Slide figures (1920x1080, 24 pt minimum text, 32 pt title) from the CB 154 AirGradient record.

    python plot_airgradient.py

Reads the CSVs next to this script, writes PNG and SVG next to it, and prints the numbers the
README quotes. Figures are 13.33 x 7.5 in at 144 dpi, so a figure placed full-slide in a 16:9 deck
shows its text at the stated point sizes.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd

HERE = Path(__file__).parent
TZ = "America/Denver"
W, H, DPI = 40 / 3, 7.5, 144

INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
LAB, LINDON, SPANISH = "#257de0", "#f47230", "#00b894"  # categorical slots 1-3, validated all-pairs
EVENT_FILL, OFF_FILL = "#fde3d6", "#f2f2f2"
THRESHOLD = 5.0  # ug/m3, the "Fine particle concentration warning" rule on the Oct 27 e-mail

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 24, "axes.titlesize": 24, "axes.labelsize": 24,
    "xtick.labelsize": 24, "ytick.labelsize": 24, "legend.fontsize": 24,
    "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.edgecolor": AXIS, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 1,
    "axes.spines.top": False, "axes.spines.right": False,
    "svg.fonttype": "path",  # glyphs as outlines, so the SVG looks the same without DejaVu Sans installed
})

# Lifetime events, from the threads (see README): (start, end or None, label)
OFFLINE = [("2026-08-11 12:00", "2026-09-11 11:20"), ("2026-09-24 11:55", "2026-09-29 15:55")]
EVENTS = [
    ("2026-02-05 13:30", None, "Feb 5 installed"),
    ("2026-04-27 12:51", None, "Apr 27 dehumidifier on"),
    ("2026-06-20", "2026-06-25", "Jun 20–24 smoke"),
    ("2026-07-04 23:20", None, "Jul 4 fireworks"),
    ("2026-07-27 13:50", None, "Jul 27 in-lab puff"),
    ("2026-08-02", "2026-08-10", "Aug 2–9 smoke"),
    ("2026-09-29 17:00", None, "Sep 29 into enclosure"),
]
# The enclosure period, zoomed (fig 5), at 5-minute resolution
ENCLOSURE_EVENTS = [
    ("2026-09-17 12:00", None, "Sep 17 2nd monitor\nplanned (DAL #150)"),
    ("2026-09-29 13:30", None, "Sep 29 dehumidifier on,\nmonitor into enclosure"),
    ("2026-10-02 13:00", None, "Oct 2 first\nsolo run"),
    ("2026-10-27 16:56", None, "Oct 27 bronze run:\nalert, fishy smell"),
    ("2026-11-10 15:25", None, "Nov 10\nbronze run"),
    ("2026-11-13 17:15", None, "Nov 13 cup\nseal smoked"),
]
RUN_DAYS = ["2026-09-29", "2026-09-30", "2026-10-02", "2026-10-06", "2026-10-08", "2026-10-21", "2026-10-22",
            "2026-10-27", "2026-10-28", "2026-11-05", "2026-11-10", "2026-11-13"]
LANES = [0.97, 0.89, 0.81, 0.73, 0.65, 0.57]


def load():
    ag = pd.read_csv(HERE / "airgradient_full_record.csv", parse_dates=["timestamp"])
    ag["t"] = ag.timestamp.dt.tz_convert(TZ)
    ag = ag.set_index("t")
    hourly = ag.drop(columns=["locationName", "timestamp"]).resample("1h").mean()
    an = pd.read_csv(HERE / "airnow_utah_county_hourly_20260701_20260708.csv", parse_dates=["hour_start_utc"])
    an["t"] = an.hour_start_utc.dt.tz_convert(TZ)
    andaily = pd.read_csv(HERE / "airnow_utah_county_daily_20260205_20261128.csv", parse_dates=["local_date"])
    return ag, hourly, an, andaily


def title(fig, text, sub=None):
    fig.text(0.012, 0.975, text, fontsize=32, fontweight="bold", va="top", ha="left", color=INK)
    if sub:
        fig.text(0.012, 0.895, sub, fontsize=24, va="top", ha="left", color=INK2)


def save(fig, name):
    for ext in ("png", "svg"):
        fig.savefig(HERE / f"{name}.{ext}", dpi=DPI)
    plt.close(fig)
    print("wrote", name)


def month_axis(ax, tz, months=None):
    ax.set_xlim(pd.Timestamp("2026-02-01", tz=tz), pd.Timestamp("2026-12-01", tz=tz))
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=months, tz=tz) if months else mdates.MonthLocator(tz=tz))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b", tz=tz))
    ax.grid(axis="x", visible=False)


def shade_offline(ax, tz=TZ):
    for a, b in OFFLINE:
        ax.axvspan(pd.Timestamp(a, tz=TZ).tz_convert(tz), pd.Timestamp(b, tz=TZ).tz_convert(tz),
                   color=OFF_FILL, zorder=0, lw=0)


def lane_labels(fig, ax, events, lanes=None):
    """Put each label in the highest free lane(s) above the data, to the right of its event if it fits."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    lanes = lanes or LANES
    left_px, right_px = ax.transAxes.transform((0, 0))[0], ax.transAxes.transform((1, 0))[0]
    lane_px = ax.transAxes.transform((0, lanes[0]))[1] - ax.transAxes.transform((0, lanes[1]))[1]
    taken = [[] for _ in lanes]
    for start, end, label in sorted(events):
        t0 = pd.Timestamp(start, tz=TZ)
        if end:
            ax.axvspan(t0, pd.Timestamp(end, tz=TZ), color=EVENT_FILL, zorder=0, lw=0)
        lines = label.split("\n")
        probe = ax.text(0, 0, label, fontsize=24)
        width = probe.get_window_extent(renderer).width + 40
        probe.remove()
        x_px = ax.transData.transform((mdates.date2num(t0), 0))[0]
        choice = None
        for lane in range(len(lanes) - len(lines) + 1):
            for left, span in ((True, (x_px, x_px + width)), (False, (x_px - width, x_px))):
                if span[0] < left_px or span[1] > right_px:
                    continue
                if all(span[1] < a or span[0] > b for k in range(lane, lane + len(lines)) for a, b in taken[k]):
                    choice = (lane, left, span)
                    break
            if choice:
                break
        if choice is None:
            raise RuntimeError(f"no room for the label {label!r}; shorten it or add a lane")
        lane, left, span = choice
        for k in range(lane, lane + len(lines)):
            taken[k].append(span)
        y = lanes[lane]
        if not end:
            ax.plot([t0, t0], [0, y], transform=ax.get_xaxis_transform(), color=INK2, lw=1.2,
                    ls=(0, (2, 3)), zorder=1)
        text = "\n".join((" " + ln) if left else (ln + " ") for ln in lines)
        line_pts = lane_px * 72 / fig.dpi
        ax.text(t0, y, text, transform=ax.get_xaxis_transform(), fontsize=24, color=INK, va="top",
                ha="left" if left else "right", linespacing=line_pts / (24 * 1.2), zorder=5)


def fig_lifetime_pm25(hourly, ag):
    fig = plt.figure(figsize=(W, H))
    title(fig, "Most of the lab's PM2.5 peaks came from outside",
          "PM2.5 (µg/m³, corrected), hourly means. Dashed line: 5 µg/m³ alert")
    ax = fig.add_axes([0.05, 0.10, 0.93, 0.72])
    s = hourly.pm02_corrected
    ax.plot(s.index, s.values, color=LAB, lw=1.5, zorder=3)
    ax.axhline(THRESHOLD, color=INK2, lw=1.5, ls="--", zorder=2)
    shade_offline(ax)
    ax.set_ylim(0, 24)
    ax.set_yticks([0, 5, 10])
    month_axis(ax, ag.index.tz)
    lane_labels(fig, ax, EVENTS)
    for d in RUN_DAYS:
        ax.plot([pd.Timestamp(d + " 12:00", tz=TZ)] * 2, [0, 0.035], transform=ax.get_xaxis_transform(),
                color=INK, lw=2.5, zorder=4, solid_capstyle="butt")
    ax.text(pd.Timestamp("2026-10-01", tz=TZ), 0.14, "atomizer runs", transform=ax.get_xaxis_transform(),
            fontsize=24, color=INK, va="bottom", ha="left")
    ax.text(pd.Timestamp("2026-08-16", tz=TZ), 0.36, "offline", transform=ax.get_xaxis_transform(),
            fontsize=24, color=INK2, va="top")
    save(fig, "fig1_lifetime_pm25")


def fig_lifetime_all(hourly, ag):
    daily = hourly.resample("1D").mean()
    panels = [("pm10", "PM10, raw (µg/m³)"), ("tvocIndex", "TVOC index"), ("noxIndex", "NOx index"),
              ("rco2", "CO₂ (ppm)"), ("atmp", "Temperature (°C)"), ("rhum", "Humidity (% RH)")]
    fig = plt.figure(figsize=(W, H))
    title(fig, "In the enclosure: warmer, drier air",
          "Same monitor, other channels: hourly (light), daily mean (dark)")
    left, right, bottom, top, gx, gy = 0.065, 0.99, 0.08, 0.79, 0.075, 0.13
    cw, ch = (right - left - 2 * gx) / 3, (top - bottom - gy) / 2
    move = pd.Timestamp("2026-09-29 17:00", tz=TZ)
    for i, (col, lab) in enumerate(panels):
        r, c = divmod(i, 3)
        ax = fig.add_axes([left + c * (cw + gx), top - (r + 1) * ch - r * gy, cw, ch])
        ax.plot(hourly.index, hourly[col], color="#b6d5f8", lw=0.8, zorder=2)
        ax.plot(daily.index, daily[col], color=LAB, lw=2, zorder=3)
        shade_offline(ax)
        ax.axvline(move, color=INK2, lw=1.2, ls=(0, (2, 3)), zorder=1)
        if col == "atmp":
            ax.text(move, 0.66, "Sep 29 into \nenclosure ", transform=ax.get_xaxis_transform(), fontsize=24,
                    color=INK, va="top", ha="right", linespacing=1.0)
        ax.set_title(lab, loc="left", fontsize=24, color=INK, pad=6)
        month_axis(ax, ag.index.tz, months=[3, 6, 9])
        ax.yaxis.set_major_locator(mticker.MaxNLocator(3))
        lo, hi = hourly[col].quantile([0.0, 0.999])
        if col == "pm10":
            ax.set_ylim(0, 12)
        elif col == "noxIndex":
            ax.set_ylim(0, 7)
        else:
            pad = (hi - lo) * 0.08
            ax.set_ylim(lo - pad, hi + pad)
    save(fig, "fig2_lifetime_all_channels")


def fig_jul4(ag, hourly, an):
    t0, t1 = pd.Timestamp("2026-07-04 19:00", tz=TZ), pd.Timestamp("2026-07-05 07:00", tz=TZ)
    five = ag.loc[t0:t1, "pm02_corrected"]
    lab_h = hourly.loc[t0:t1 - pd.Timedelta(hours=1), "pm02_corrected"]
    half = pd.Timedelta(minutes=30)
    show0, show1 = pd.Timestamp("2026-07-04 20:00", tz=TZ), pd.Timestamp("2026-07-04 22:30", tz=TZ)
    fig = plt.figure(figsize=(W, H))
    title(fig, "July 4: lab PM2.5 rose an hour after outdoors",
          "PM2.5 (µg/m³), Jul 4–5, 2026, MDT. Dots: hourly means")
    top = fig.add_axes([0.075, 0.515, 0.75, 0.255])
    bot = fig.add_axes([0.075, 0.10, 0.75, 0.335], sharex=top)
    for ax in (top, bot):
        ax.axvspan(show0, show1, color=EVENT_FILL, lw=0, zorder=0)
        ax.grid(axis="x", visible=False)
    top.text(show0, 0.95, " Stadium\n of Fire", transform=top.get_xaxis_transform(), va="top", ha="left",
             fontsize=24, color=INK, linespacing=1.0)
    for site, color, ylab in [("Spanish Fork", SPANISH, 6.5), ("Lindon", LINDON, 15.5)]:
        s = an[an.site == site].set_index("t").loc[t0:t1 - pd.Timedelta(hours=1), "pm25_ugm3"]
        top.plot(s.index + half, s.values, color=color, lw=2, marker="o", ms=9, mec="white", mew=2, zorder=4)
        top.text(t1, ylab, " " + site, color=INK, fontsize=24, va="center", ha="left")
    top.set_ylim(0, 27)
    top.set_yticks([0, 10, 20])
    top.text(0, 1.02, "Outdoors: AirNow monitors", transform=top.transAxes, va="bottom", ha="left",
             fontsize=24, color=INK2)
    plt.setp(top.get_xticklabels(), visible=False)
    bot.axhline(THRESHOLD, color=INK2, lw=1.5, ls="--", zorder=1)
    bot.text(t1, THRESHOLD, " alert, 5", va="center", ha="left", fontsize=24, color=INK2)
    bot.plot(five.index + pd.Timedelta(minutes=2.5), five.values, color=LAB, lw=1.2, alpha=0.55, zorder=3)
    bot.plot(lab_h.index + half, lab_h.values, color=LAB, lw=2, marker="o", ms=9, mec="white", mew=2, zorder=4)
    bot.text(t1, lab_h.iloc[-1], " CB 154", color=INK, fontsize=24, va="center", ha="left")
    bot.text(0, 1.02, "Lab, CB 154. Thin line: 5-minute means", transform=bot.transAxes, va="bottom",
             ha="left", fontsize=24, color=INK2)
    cross = five[five >= THRESHOLD].index[0]
    peak_t, peak = five.idxmax(), five.max()
    bot.annotate(f"over 5 from {cross:%H:%M}; peak {peak:.1f} at {peak_t:%H:%M}",
                 xy=(peak_t + pd.Timedelta(minutes=4), peak), xytext=(pd.Timestamp("2026-07-05 00:40", tz=TZ), 6.9),
                 fontsize=24, color=INK, va="center", ha="left",
                 arrowprops=dict(arrowstyle="-", color=INK2, lw=1.2, shrinkA=4, shrinkB=4))
    bot.set_ylim(0, 8.5)
    bot.set_yticks([0, 5])
    bot.set_xlim(t0, t1)
    bot.xaxis.set_major_locator(mdates.HourLocator(byhour=[20, 22, 0, 2, 4, 6], tz=ag.index.tz))
    bot.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M", tz=ag.index.tz))
    save(fig, "fig3_jul4_fireworks")
    return cross, peak_t, peak


def fig_enclosure(ag):
    t0, t1 = pd.Timestamp("2026-09-11", tz=TZ), pd.Timestamp("2026-11-30", tz=TZ)
    five = ag.loc[t0:t1, "pm02_corrected"].resample("5min").mean()  # NaN in gaps, so outages show as breaks
    fig = plt.figure(figsize=(W, H))
    title(fig, "In the enclosure, bronze runs made the spikes",
          "Inside the atomizer enclosure. PM2.5 (µg/m³, corrected), 5-min means")
    ax = fig.add_axes([0.05, 0.10, 0.93, 0.72])
    ax.plot(five.index, five.values, color=LAB, lw=1.2, zorder=3)
    ax.axhline(THRESHOLD, color=INK2, lw=1.5, ls="--", zorder=2)
    shade_offline(ax)
    ax.text(pd.Timestamp("2026-09-24 14:00", tz=TZ), 0.30, " offline:\n network", transform=ax.get_xaxis_transform(),
            fontsize=24, color=INK2, va="top", linespacing=1.0)
    for d in RUN_DAYS:
        ax.plot([pd.Timestamp(d + " 12:00", tz=TZ)] * 2, [0, 0.035], transform=ax.get_xaxis_transform(),
                color=INK, lw=3, zorder=4, solid_capstyle="butt")
    ax.text(pd.Timestamp("2026-11-14", tz=TZ), 0.012, " run days", transform=ax.get_xaxis_transform(),
            fontsize=24, color=INK, va="bottom", ha="left")
    ax.set_ylim(0, 36)
    ax.set_yticks([0, 5, 10, 15])
    ax.set_xlim(t0, t1)
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonthday=[1, 15], tz=ag.index.tz))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %-d", tz=ag.index.tz))
    ax.grid(axis="x", visible=False)
    lane_labels(fig, ax, ENCLOSURE_EVENTS)
    save(fig, "fig5_enclosure_runs")


def fig_lab_vs_outdoor(hourly, andaily):
    lab = hourly.pm02_corrected.resample("1D").mean()
    lab.index = lab.index.tz_localize(None).normalize()
    out = andaily.pivot_table(index="local_date", columns="site", values="pm25_24h_ugm3")
    fig = plt.figure(figsize=(W, H))
    title(fig, "Indoors ran at 5% of outdoors; 13% in smoke",
          "Daily mean PM2.5 (µg/m³), log scale. Outdoors: AirNow monitors")
    ax = fig.add_axes([0.065, 0.10, 0.76, 0.70])
    for a, b in OFFLINE:
        ax.axvspan(pd.Timestamp(a), pd.Timestamp(b), color=OFF_FILL, zorder=0, lw=0)
    for start, end, label, side in [("2026-06-20", "2026-06-25", "Jun smoke", "right"),
                                    ("2026-08-02", "2026-08-10", "Aug smoke", "left")]:
        ax.axvspan(pd.Timestamp(start), pd.Timestamp(end), color=EVENT_FILL, zorder=0, lw=0)
        ax.text(pd.Timestamp(start if side == "right" else end), 0.97, label, transform=ax.get_xaxis_transform(),
                fontsize=24, va="top", ha=side, color=INK)
    for site, color, y in [("Spanish Fork", SPANISH, 4.0), ("Lindon", LINDON, 14.0)]:
        s = out[site]
        ax.plot(s.index, s.values, color=color, lw=2, zorder=3)
        ax.text(pd.Timestamp("2026-12-03"), y, site, fontsize=24, color=INK, va="center")
    ax.plot(lab.index, lab.values, color=LAB, lw=2.2, zorder=4)
    ax.text(pd.Timestamp("2026-12-03"), 0.25, "CB 154 lab", fontsize=24, color=INK, va="center")
    ax.set_yscale("log")
    ax.set_ylim(0.025, 40)
    ax.set_yticks([0.1, 1, 10])
    ax.set_yticklabels(["0.1", "1", "10"])
    ax.yaxis.set_minor_formatter(mticker.NullFormatter())
    ax.set_xlim(pd.Timestamp("2026-02-01"), pd.Timestamp("2026-12-01"))
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.grid(axis="x", visible=False)
    save(fig, "fig4_lab_vs_outdoor_daily")
    j = pd.concat([lab.rename("lab"), out], axis=1).dropna()
    j["io_lindon"] = j.lab / j.Lindon
    return j


def main():
    ag, hourly, an, andaily = load()
    fig_lifetime_pm25(hourly, ag)
    fig_lifetime_all(hourly, ag)
    cross, peak_t, peak = fig_jul4(ag, hourly, an)
    j = fig_lab_vs_outdoor(hourly, andaily)
    fig_enclosure(ag)
    print(f"Jul 4: crossed {THRESHOLD} at {cross}, 5-min peak {peak} at {peak_t}")
    smoke = j.index.isin(pd.date_range("2026-06-20", "2026-06-24")) | j.index.isin(pd.date_range("2026-08-02", "2026-08-09"))
    print("indoor/outdoor (lab/Lindon, daily) median: smoke-free", round(j.io_lindon[~smoke].median(), 3),
          "smoke days", round(j.io_lindon[smoke].median(), 3), "; correlation", round(j.lab.corr(j.Lindon), 2))


if __name__ == "__main__":
    main()
