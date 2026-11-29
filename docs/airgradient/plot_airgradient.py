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
    "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "none",
})

# Lifetime events: (start, end or None, label, label top as a fraction of the axis height, side)
OFFLINE = [("2026-08-11 12:00", "2026-09-11 11:20"), ("2026-09-24 11:55", "2026-09-29 15:55")]
EVENTS = [
    ("2026-02-05 13:00", None, "Feb 5\nfirst reading", 0.97, "left"),
    ("2026-06-20", "2026-06-25", "Jun 20–24\nwildfire smoke", 0.97, "right"),
    ("2026-07-04 23:20", None, "Jul 4\nfireworks", 0.70, "right"),
    ("2026-07-27 14:15", None, "Jul 27\nin-lab source", 0.97, "left"),
    ("2026-08-02", "2026-08-10", "Aug 2–9\nsmoke", 0.70, "left"),
    ("2026-09-29 16:00", None, "Sep 29\ninto enclosure", 0.97, "left"),
    ("2026-10-27 16:50", None, "Oct 27\nCu–Ni run", 0.70, "left"),
    ("2026-11-10 15:25", None, "Nov 10\n& 13", 0.36, "right"),
    ("2026-11-13 17:15", None, "", 0.45, "left"),
]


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


def mark_events(ax, events, labels=True, tz=TZ):
    for a, b in OFFLINE:
        ax.axvspan(pd.Timestamp(a, tz=TZ).tz_convert(tz), pd.Timestamp(b, tz=TZ).tz_convert(tz),
                   color=OFF_FILL, zorder=0, lw=0)
    for start, end, label, yfrac, side in events:
        t0 = pd.Timestamp(start, tz=TZ)
        if end:
            t1 = pd.Timestamp(end, tz=TZ)
            ax.axvspan(t0, t1, color=EVENT_FILL, zorder=0, lw=0)
            tx = t0 if side == "right" else t1
        else:
            ax.axvline(t0, color=INK2, lw=1.2, ls=(0, (2, 3)), zorder=1)
            tx = t0
        if labels and label:
            lines = [(" " + ln) if side == "left" else (ln + " ") for ln in label.split("\n")]
            ax.text(tx, yfrac, "\n".join(lines), transform=ax.get_xaxis_transform(), fontsize=24, color=INK,
                    va="top", ha=side, linespacing=1.0, zorder=5)


def fig_lifetime_pm25(hourly, ag):
    fig = plt.figure(figsize=(W, H))
    title(fig, "Most of the lab's PM2.5 peaks came from outside",
          "CB 154 AirGradient, PM2.5 (corrected), hourly means. Dashed: 5 µg/m³ alert")
    ax = fig.add_axes([0.065, 0.10, 0.905, 0.70])
    s = hourly.pm02_corrected
    ax.plot(s.index, s.values, color=LAB, lw=1.5, zorder=3)
    ax.axhline(THRESHOLD, color=INK2, lw=1.5, ls="--", zorder=2)
    mark_events(ax, EVENTS)
    ax.set_ylim(0, 13)
    ax.set_yticks([0, 5, 10])
    ax.set_ylabel("µg/m³")
    month_axis(ax, ag.index.tz)
    ax.text(pd.Timestamp("2026-08-15", tz=TZ), 0.30, "offline", transform=ax.get_xaxis_transform(),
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
    marks = [e for e in EVENTS if e[2].startswith(("Jul 4", "Sep 29", "Oct 27"))]
    for i, (col, lab) in enumerate(panels):
        r, c = divmod(i, 3)
        ax = fig.add_axes([left + c * (cw + gx), top - (r + 1) * ch - r * gy, cw, ch])
        ax.plot(hourly.index, hourly[col], color="#b6d5f8", lw=0.8, zorder=2)
        ax.plot(daily.index, daily[col], color=LAB, lw=2, zorder=3)
        mark_events(ax, marks, labels=False)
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
    print(f"Jul 4: crossed {THRESHOLD} at {cross}, 5-min peak {peak} at {peak_t}")
    smoke = j.index.isin(pd.date_range("2026-06-20", "2026-06-24")) | j.index.isin(pd.date_range("2026-08-02", "2026-08-09"))
    print("indoor/outdoor (lab/Lindon, daily) median: smoke-free", round(j.io_lindon[~smoke].median(), 3),
          "smoke days", round(j.io_lindon[smoke].median(), 3), "; correlation", round(j.lab.corr(j.Lindon), 2))


if __name__ == "__main__":
    main()
