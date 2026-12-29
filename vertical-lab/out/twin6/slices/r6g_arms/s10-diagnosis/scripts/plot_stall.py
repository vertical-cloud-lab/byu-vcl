"""The figure: (a) the resumed run's simulated day against UTC time, from the worker's --locals stack samples, and
(b) the stuck fit's L-BFGS-B iterations against UTC time, from the --locals samples inside it.
Usage: plot_stall.py DUMPS_DIR OUT.png"""
import datetime as dt, glob, re, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

SERIES, TEXT, TEXT2, GRID, SURF = "#257de0", "#191919", "#666666", "#e6e6e6", "#ffffff"


def frames(txt):
    out, cur = [], None
    for line in txt.splitlines():
        m = re.match(r"^    (\S.*?) \((.+?):(\d+)\)$", line)
        if m:
            cur = [m.group(1), {}]
            out.append(cur)
            continue
        m = re.match(r"^            (\w+): (.*)$", line)
        if m and cur is not None:
            cur[1][m.group(1)] = m.group(2)
    return out


day_pts, it_pts = [], []
for p in glob.glob(sys.argv[1] + "/*_locals.txt"):
    txt = open(p).read()
    h = re.match(r"# (\S+) cpu_s=(\S+)", txt.splitlines()[0])
    t = dt.datetime.strptime(h.group(1), "%Y-%m-%dT%H:%M:%SZ")
    F = {f[0]: f[1] for f in reversed(frames(txt))}
    step = F.get("Twin6.run_async", {}).get("step")
    if step:
        day_pts.append((t, int(step) / 24.0))
    if "_minimize_lbfgsb" in F and "n_iterations" in F["_minimize_lbfgsb"]:
        it_pts.append((t, int(F["_minimize_lbfgsb"]["n_iterations"])))
day_pts.sort()
it_pts.sort()

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GRID, "axes.linewidth": 1,
                     "xtick.color": TEXT2, "ytick.color": TEXT2, "axes.labelcolor": TEXT2, "text.color": TEXT})
fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.2), dpi=150, facecolor=SURF)
fmt = mdates.DateFormatter("%H:%M")
for ax in (a, b):
    ax.set_facecolor(SURF)
    ax.grid(True, color=GRID, linewidth=1, linestyle="-")
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.xaxis.set_major_formatter(fmt)
    ax.set_xlabel("UTC, 2026-12-24")

T, D = zip(*day_pts)
a.plot(T, D, color=SERIES, linewidth=2, solid_joinstyle="round", solid_capstyle="round", zorder=3)
a.plot(T, D, "o", color=SERIES, markersize=5, markeredgecolor=SURF, markeredgewidth=1.5, zorder=4)
a.axhline(1806.54, color=TEXT2, linewidth=1.5, linestyle=(0, (6, 4)), zorder=2)
a.text(T[-1], 1806.54 - 8, "day 1806.5 (hour 43,357):\nthe print-node refit, 4,095 rows", color=TEXT2, fontsize=9, va="top", ha="right")
a.set_ylabel("simulated day")
a.set_title("(a) The resumed run's simulated day", loc="left", fontsize=11, color=TEXT)
a.set_ylim(1440, 1830)

T2, I2 = zip(*it_pts)
b.plot(T2, I2, color=SERIES, linewidth=2, solid_joinstyle="round", solid_capstyle="round", zorder=3)
b.plot(T2, I2, "o", color=SERIES, markersize=5, markeredgecolor=SURF, markeredgewidth=1.5, zorder=4)
b.annotate(f"iteration {I2[-1]} at {T2[-1]:%H:%M}", (T2[-1], I2[-1]), xytext=(-8, 8), textcoords="offset points",
           ha="right", color=TEXT, fontsize=9)
b.set_ylabel("L-BFGS-B iterations (output 0, attempt 1)")
b.set_title("(b) The stuck fit: iterations keep rising", loc="left", fontsize=11, color=TEXT)
b.set_ylim(0, max(I2) * 1.12)
fig.text(0.01, 0.01, "The worker of bench6 ids, resumed from the day-1446 checkpoint on an AMD EPYC 7763 (GitHub-hosted). Points: py-spy "
         "--locals stack samples. Measured.\n05:13-05:17 UTC: two extra loads on the runner to measure the slowdown from sharing it (section 6).", color=TEXT2, fontsize=8)
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(sys.argv[2], facecolor=SURF)
print("days", len(day_pts), "iters", len(it_pts), "last", it_pts[-1])
