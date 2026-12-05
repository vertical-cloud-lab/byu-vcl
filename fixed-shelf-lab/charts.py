"""Animated benchmark charts for the second fixed-shelf film (issue 505), drawn with matplotlib, 1920 x 1080 at 30 fps.

    python3 charts.py frames <chart>          # how many frames it has
    python3 charts.py still <chart> <t> <out.png>
    python3 charts.py render <chart> <out.mp4>

Charts: ``price`` (ten-year cost, bench/price/results.json), ``install`` (installation complexity, same file),
``campaign`` (the two-year campaigns replayed through each layout, bench/campaign/results.json) and ``verdict`` (the
summary card). Colour follows the layout family, never the rank: VLM blue, flat benches aqua, fixed shelves orange
(the first three slots of the dataviz skill's reference palette, which validate all-pairs).
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
matplotlib.rcParams["text.parse_math"] = False                # dollar amounts are text, not maths
import matplotlib.pyplot as plt                        # noqa: E402
from matplotlib import font_manager                     # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402
import numpy as np                                      # noqa: E402

HERE = Path(__file__).resolve().parent
FPS = int(os.environ.get("FSL_FPS", "30"))
W, H = (int(v) for v in os.environ.get("FSL_SIZE", "1920x1080").split("x"))
for f in ("Regular", "Semibold", "Bold"):
    p = f"/usr/share/fonts/truetype/lato/Lato-{f}.ttf"
    if os.path.exists(p):
        font_manager.fontManager.addfont(p)
plt.rcParams.update({"font.family": "Lato", "font.size": 16, "axes.edgecolor": "#c9cdd2", "axes.linewidth": 1.0,
                     "xtick.color": "#666666", "ytick.color": "#191919", "text.color": "#191919"})

INK, INK2, GRID, SURF = "#191919", "#666666", "#e6e8eb", "#ffffff"
FAM = {"vlm": "#257de0", "flat": "#00b894", "fixed": "#f47230"}
FAM_NAME = {"vlm": "Vertical lift module", "flat": "Flat benches", "fixed": "Fixed shelves"}


def tint(hexc, k):
    """Mix a colour with white: k = 1 the colour, 0 white."""
    c = np.array([int(hexc[i:i + 2], 16) for i in (1, 3, 5)]) / 255.0
    return tuple(1 - k * (1 - c))


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def fade(t, a, b, d=0.4):
    return min(ease((t - a) / d), ease((b - t) / d)) if b > a else 0.0


def load(rel, default=None):
    try:
        return json.loads((HERE / rel).read_text())
    except (OSError, ValueError):
        return default


def money(v):
    return f"${v / 1e6:.2f}M" if abs(v) >= 1e6 else f"${v / 1e3:.0f}k"


def family(key):
    k = key.lower()
    return "vlm" if k.startswith("vlm") else ("flat" if k.startswith("flat") else "fixed")


# ---------------------------------------------------------------- frame plumbing
class Chart:
    dur = 10.0

    def draw(self, fig, t):
        raise NotImplementedError

    def frames(self):
        return int(round(self.dur * FPS))

    def image(self, t):
        fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=SURF)
        self.draw(fig, t)
        fig.canvas.draw()
        img = np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy()
        plt.close(fig)
        return img


def header(fig, kicker, title, sub, a=1.0, color="#257de0"):
    fig.text(0.045, 0.925, kicker.upper(), fontsize=17, fontweight="bold", color=color, alpha=a)
    fig.text(0.045, 0.865, title, fontsize=38, fontweight="bold", color=INK, alpha=a)
    if sub:
        fig.text(0.045, 0.825, sub, fontsize=18, color=INK2, alpha=a)


def footer(fig, txt, a=1.0):
    fig.text(0.045, 0.03, txt, fontsize=14, color=INK2, alpha=a)


def legend_row(fig, items, x, y, a=1.0):
    """items: [(colour, label)] drawn as swatches in a row (figure fraction)."""
    for col, lab in items:
        fig.patches.append(FancyBboxPatch((x, y), 0.014, 0.022, boxstyle="round,pad=0,rounding_size=0.003",
                                          transform=fig.transFigure, facecolor=col, edgecolor="none", alpha=a))
        txt = fig.text(x + 0.019, y + 0.011, lab, fontsize=16, color=INK, va="center", alpha=a)
        x += 0.03 + 0.0064 * len(lab)


# ---------------------------------------------------------------- 1 price
PRICE_GROUPS = [("One lab: 45-48 tray positions", ["VLM", "flat", "flat45", "A", "B"]),
                ("Four labs: 180-192 positions", ["VLMx4", "flat45x4", "A2", "A3", "B2", "B3"])]
SHORT = {"VLM": "VLM, 2 Shuttles", "flat": "Flat, 43 instruments", "flat45": "Flat, 45 bench spots",
         "A": "A, 2 gantries", "B": "B, 1 portal", "VLMx4": "VLM, 8 Shuttles", "flat45x4": "Flat, 180 bench spots",
         "A2": "A2, 8 gantries", "A3": "A3, 4 travelling", "B2": "B2, 4 portals", "B3": "B3, 2 travelling"}


class Price(Chart):
    dur = 21.0

    def __init__(self):
        self.d = load("bench/price/results.json", {"layouts": {}})

    def parts(self, key):
        L = self.d["layouts"][key]
        cap = L["capital"]["mid"]
        up = 10 * L["yearly_cash"]["mid"] + L.get("replacements", {}).get("mid", 0.0)
        fl = 10 * L["yearly_floor"]["mid"]
        return cap, up, fl, L["ten_year"]["low"], L["ten_year"]["high"]

    def draw(self, fig, t):
        header(fig, "Benchmark · 1 of 3", "Ten years of cost", "Capital, then ten years of upkeep and of floor "
               "space (mid estimates; whiskers run from every line's low to its high)", fade(t, 0.0, 99, 0.5))
        segs = [("Capital", 1.0), ("Upkeep and replacements, 10 years", 0.55), ("Floor space, 10 years", 0.25)]
        legend_row(fig, [(tint("#7a7f87", k), n) for n, k in segs], 0.045, 0.765, fade(t, 0.6, 99, 0.5))
        for gi, (gname, keys) in enumerate(PRICE_GROUPS):
            keys = [k for k in keys if k in self.d["layouts"]]
            if not keys:
                continue
            ax = fig.add_axes([0.13 + gi * 0.465, 0.255, 0.33, 0.45])
            vals = [self.parts(k) for k in keys]
            xmax = max(v[4] for v in vals) * 1.08
            t0 = 1.2 + gi * 5.6
            for i, (k, (cap, up, fl, lo, hi)) in enumerate(zip(keys, vals)):
                y = len(keys) - 1 - i
                g = ease((t - (t0 + 0.55 * i)) / 1.2)
                col = FAM[family(k)]
                x = 0.0
                for v, kk in ((cap, 1.0), (up, 0.55), (fl, 0.25)):
                    w = v * g
                    ax.add_patch(FancyBboxPatch((x, y - 0.32), max(w - xmax * 0.002, 0), 0.64,
                                                boxstyle="round,pad=0,rounding_size=0.06",
                                                mutation_aspect=1 / (xmax * 3.2), facecolor=tint(col, kk),
                                                edgecolor="none"))
                    x += w
                wa = fade(t, t0 + 0.55 * i + 1.2, 99, 0.4)
                ax.plot([lo, hi], [y, y], color=INK, lw=1.6, alpha=0.7 * wa, solid_capstyle="butt")
                for xx in (lo, hi):
                    ax.plot([xx, xx], [y - 0.12, y + 0.12], color=INK, lw=1.6, alpha=0.7 * wa)
                tot = cap + up + fl
                ax.text(hi + xmax * 0.012, y, money(tot), va="center", fontsize=17, fontweight="bold",
                        color=INK, alpha=wa)
                ax.text(-xmax * 0.015, y, SHORT.get(k, k), va="center", ha="right", fontsize=17, color=INK,
                        alpha=fade(t, t0 - 0.4, 99, 0.4))
            ax.set_xlim(0, xmax * 1.16)
            ax.set_ylim(-0.7, len(keys) - 0.3)
            ax.set_yticks([])
            ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"${v / 1e6:.0f}M"))
            ax.tick_params(axis="x", labelsize=14, length=0)
            ax.grid(axis="x", color=GRID, lw=1)
            ax.set_axisbelow(True)
            for sp in ("top", "right", "left"):
                ax.spines[sp].set_visible(False)
            ax.set_title(gname, loc="left", fontsize=20, fontweight="bold", color=INK, pad=14,
                         alpha=fade(t, t0 - 0.5, 99, 0.4))
        # the takeaway
        a = fade(t, 14.0, 99, 0.6)
        if a > 0:
            L = self.d["layouts"]
            def mid(k):
                return L[k]["ten_year"]["mid"]
            lines = []
            if "A" in L and "VLM" in L:
                lines.append(f"One lab: A costs {money(mid('A') - mid('VLM'))} more than the VLM lab over ten years, "
                             f"B {money(mid('B') - mid('VLM'))} more (mid).")
            if "B3" in L and "VLMx4" in L:
                dlt = mid("B3") - mid("VLMx4")
                word = "less" if dlt < 0 else "more"
                lines.append(f"Four labs: B3 is {money(abs(dlt))} {word} than eight Shuttles, inside a spread of "
                             f"{money(L['B3']['ten_year']['low'])}-{money(L['B3']['ten_year']['high'])}.")
            st = L.get("A", {}).get("yearly_staff_not_in_totals")
            if st:
                lines.append(f"Not counted: the safety staff time, {money(st['low'])}-{money(st['high'])} a year "
                             f"for A, mostly a second person on the floor whenever someone is raised.")
            fig.text(0.5, 0.035, "\n".join(lines), ha="center", va="bottom", fontsize=16, color="#ffffff",
                     alpha=a, linespacing=1.5, parse_math=False,
                     bbox=dict(boxstyle="round,pad=0.6", facecolor="#1e2530", edgecolor="none", alpha=0.9 * a))


# ---------------------------------------------------------------- 2 installation complexity
INSTALL_ORDER = ["flat", "flat45x4", "VLM", "VLMx4", "A", "B", "A2", "A3", "B2", "B3"]
CRIT = [("trades", "Trades"), ("permits", "Permits"), ("lead", "Lead\ntime"), ("install", "On\nsite"),
        ("floor", "Floor\nworks"), ("building", "Building\nheight"), ("custom", "Custom\nparts"),
        ("units", "Robot\nbuilds"), ("teach", "Positions\nto teach")]
SEQ = "#4b5563"                                          # a neutral slate ramp: not a family's colour


class Install(Chart):
    dur = 16.0

    def __init__(self):
        d = load("bench/price/results.json", {"meta": {}})
        self.s = d.get("meta", {}).get("install_scores", {})

    def draw(self, fig, t):
        header(fig, "Benchmark · 2 of 3", "Installation complexity", "Nine criteria, each scored 0-3 by a written "
               "rubric (bench/price/README.md); higher is harder", fade(t, 0.0, 99, 0.5))
        keys = [k for k in INSTALL_ORDER if k in self.s]
        if not keys:
            return
        ax = fig.add_axes([0.20, 0.10, 0.56, 0.66])
        n, m = len(keys), len(CRIT)
        blue = "#257de0"
        for j, (ck, cname) in enumerate(CRIT):
            ca = fade(t, 1.0 + 0.55 * j, 99, 0.45)
            ax.text(j, n - 0.25 + 0.1, cname, ha="center", va="bottom", fontsize=15, color=INK2, alpha=ca,
                    rotation=0)
            for i, k in enumerate(keys):
                v = int(self.s[k].get(ck, 0))
                y = n - 1 - i
                ax.add_patch(FancyBboxPatch((j - 0.44, y - 0.40), 0.88, 0.80, boxstyle="round,pad=0,rounding_size=0.08",
                                            facecolor=tint(SEQ, 0.10 + 0.30 * v), edgecolor="none", alpha=ca))
                ax.text(j, y, str(v), ha="center", va="center", fontsize=17, fontweight="bold",
                        color="#ffffff" if v >= 2 else INK, alpha=ca)
        for i, k in enumerate(keys):
            y = n - 1 - i
            ax.text(-0.65, y, SHORT.get(k, k), ha="right", va="center", fontsize=17, color=INK,
                    alpha=fade(t, 0.5, 99, 0.4))
        ax.set_xlim(-0.6, m - 0.4)
        ax.set_ylim(-0.6, n + 0.5)
        ax.axis("off")
        # totals as bars, coloured by family
        bx = fig.add_axes([0.79, 0.10, 0.17, 0.66 * (n + 0.0) / (n + 1.1)])
        ta = 1.0 + 0.55 * m
        for i, k in enumerate(keys):
            y = n - 1 - i
            tot = sum(int(self.s[k].get(c, 0)) for c, _ in CRIT)
            g = ease((t - ta - 0.15 * i) / 1.0)
            bx.add_patch(FancyBboxPatch((0, y - 0.32), tot * g, 0.64, boxstyle="round,pad=0,rounding_size=0.06",
                                        mutation_aspect=1 / 6.0, facecolor=FAM[family(k)], edgecolor="none"))
            bx.text(tot * g + 0.6, y, f"{tot}", va="center", fontsize=18, fontweight="bold", color=INK,
                    alpha=fade(t, ta + 0.15 * i + 0.8, 99, 0.3))
        bx.set_xlim(0, 31)
        bx.set_ylim(-0.6, n - 0.4)
        bx.axis("off")
        fig.text(0.79, 0.775, "Total, of 27", fontsize=16, color=INK2, alpha=fade(t, ta - 0.3, 99, 0.4))
        legend_row(fig, [(FAM[f], FAM_NAME[f]) for f in ("vlm", "flat", "fixed")], 0.20, 0.045,
                   fade(t, ta + 1.5, 99, 0.4))


# ---------------------------------------------------------------- 3 the two-year campaigns
class Campaign(Chart):
    dur = 28.0

    def __init__(self):
        self.d = load("bench/campaign/results.json", {})

    def draw(self, fig, t):
        header(fig, "Benchmark · 3 of 3", "Two simulated years, replayed through each layout",
               "The digital twin's round-5 campaigns (PR #405) through PR #410's queue model, with outside users",
               fade(t, 0.0, 99, 0.5))
        from charts_campaign import draw_campaign  # written once the replay's results are in
        draw_campaign(fig, t, self.d)


class Verdict(Chart):
    dur = 15.0

    def draw(self, fig, t):
        from charts_campaign import draw_verdict
        draw_verdict(fig, t)


CHARTS = {"price": Price, "install": Install, "campaign": Campaign, "verdict": Verdict}


def render(name, out):
    ch = CHARTS[name]()
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
           str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(ch.frames()):
        ff.stdin.write(np.ascontiguousarray(ch.image(f / FPS)).tobytes())
    ff.stdin.close()
    ff.wait()


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    cmd = sys.argv[1]
    if cmd == "frames":
        print(CHARTS[sys.argv[2]]().frames())
    elif cmd == "still":
        from PIL import Image
        Image.fromarray(CHARTS[sys.argv[2]]().image(float(sys.argv[3]))).save(sys.argv[4])
    elif cmd == "render":
        render(sys.argv[2], sys.argv[3])
