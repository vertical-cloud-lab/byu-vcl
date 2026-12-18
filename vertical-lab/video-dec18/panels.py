#!/usr/bin/env python3
"""The Dec 18 video's overlays, one transparent 1920 x 1080 PNG per frame, from twin_track.json and shots.json.

    python3 panels.py --frame 2100 --out /tmp/p.png        # one frame (n = t * 30)
    python3 panels.py --frames 0-4049 --outdir /tmp/panels  # a range -> panel_00000.png ... (--workers N, default 4)
    python3 panels.py --samples                             # the six sample frames -> samples/

Deterministic: the same inputs give the same bytes (Agg, fonts bundled with matplotlib, no clocks, no randomness).
Needs numpy, matplotlib and Pillow only. Everything it draws is simulated, and it says so on every frame.

What is drawn when (shots.json):
* every frame: the "Simulated" tag, top right;
* S1 (0-10 s): the title, 0.8-7.5 s;
* S2 (10-45 s): each sub-shot's step label, lower left, with a six-step strip;
* S3 (45-70 s): the right 40 % (768 x 1080): the day counter, the two proposed aluminum alloys and where they are, the
  station queues, and the display model's prediction +/- 1 sd against the measurements as they arrive;
* S4 (70-115 s): the right 40 %: best so far for aluminum and copper against time, the replay seed's line over the
  16-seed band for each lab, the targets, the milestones, and counters (alloys tested, spend, busy-%);
* S5 (115-135 s): the headline numbers (115-130.5 s) in the right 40 %, then the end card (130.5-135 s), full frame.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from functools import lru_cache
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

HERE = Path(__file__).resolve().parent
W, H = 1920, 1080
FPS = 30
PX, PW = 1152, 768                       # the right 40 %
FONT_DIR = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
REG, BOLD = str(FONT_DIR / "DejaVuSans.ttf"), str(FONT_DIR / "DejaVuSans-Bold.ttf")

# colors: the lab's family colors (colour_coding.FAMILY: Al blue, Cu orange), the blue one step lighter for the dark
# panel; the conventional lab is a neutral gray, always dashed and named (never color alone)
AL, CU, CONV = "#3D9BE9", "#E69F00", "#A0A7B0"
INK, INK2, INK3 = (236, 239, 243), (170, 178, 189), (120, 128, 140)
BG = (16, 20, 27)
PANEL_ALPHA = 236
FAM = {"aluminum": AL, "copper": CU}


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


@lru_cache(maxsize=None)
def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else REG, size)


@lru_cache(maxsize=1)
def data():
    return json.loads((HERE / "twin_track.json").read_text())


@lru_cache(maxsize=1)
def shots():
    s = json.loads((HERE / "shots.json").read_text())
    s["_by"] = {x["id"]: x for x in s["shots"]}
    return s


# ------------------------------------------------------------------------------------------------ time and days
def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def fade(t, t0, t1, f=0.5):
    """0..1 opacity: fades in from t0, out to t1."""
    if t < t0 or t > t1:
        return 0.0
    return min(1.0, (t - t0) / f, (t1 - t) / f)


def s3_day(t):
    m = shots()["day_map"]["S3"]
    k = m.get("keyframes") or [[m["t"][0], m["day"][0]], [m["t"][1], m["day"][1]]]
    ts, ds = zip(*k)
    return float(np.interp(t, ts, ds))


def s4_day(t):
    m = shots()["day_map"]["S4"]
    t0, t1 = m["t"]
    d1 = m["day"][1]
    if t >= t1:
        return float(d1)
    u = max(0.0, (t - t0) / (t1 - t0))
    return float(d1 * (math.exp(3 * u) - 1) / (math.exp(3) - 1))


def at(arr, day):
    """a daily array's value at a fractional day (linear between days)."""
    i = int(math.floor(day))
    if i >= len(arr) - 1:
        return arr[-1]
    a, b = arr[i], arr[i + 1]
    return a + (b - a) * (day - i)


# ------------------------------------------------------------------------------------------------ drawing helpers
def rgba(c, a=255):
    c = hex_rgb(c) if isinstance(c, str) else c
    return (*c[:3], int(a))


def text(d, xy, s, size, color=INK, bold=False, anchor="la", alpha=255):
    d.text(xy, s, font=font(size, bold), fill=rgba(color, alpha), anchor=anchor)


def tw(s, size, bold=False):
    return font(size, bold).getlength(s)


def fmt_usd(v):
    return f"${v / 1e6:.1f}M" if v >= 1e6 else f"${v / 1e3:.0f}k"


def comp_name(c):
    """'Al-3.1Ce-1.0Zr' from wt%: the base element first, then the rest, largest first."""
    base = "Al" if "Al" in c else "Cu"
    rest = sorted(((v, k) for k, v in c.items() if k != base), reverse=True)
    return base + "".join(f"-{v:.1f}{k}" if v >= 0.95 else f"-{v:.2f}{k}" for v, k in rest)


def panel_bg(img, alpha=1.0):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rectangle([PX, 0, W, H], fill=rgba(BG, PANEL_ALPHA * alpha))
    d.line([PX, 0, PX, H], fill=rgba((60, 68, 80), 255 * alpha), width=2)
    img.alpha_composite(ov)


def simulated_tag(img):
    L = shots()["layout"]["simulated_tag"]
    d = ImageDraw.Draw(img)
    x, y, w, h = L["x"], L["y"], L["w"], L["h"]
    d.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=rgba((12, 14, 18), 200),
                        outline=rgba((235, 235, 235), 220), width=2)
    text(d, (x + w / 2, y + h / 2 + 1), "Simulated", 24, INK, bold=True, anchor="mm")


def fig_to_img(fig):
    fig.canvas.draw()
    a = np.asarray(fig.canvas.buffer_rgba()).copy()
    plt.close(fig)
    return Image.fromarray(a, "RGBA")


def style_axes(ax, ink="#AAB2BD"):
    ax.set_facecolor((0, 0, 0, 0))
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#4A525E")
        ax.spines[s].set_linewidth(1.0)
    ax.tick_params(colors=ink, labelsize=11, length=3, width=0.8)
    ax.grid(axis="y", color="#2C333D", linewidth=0.8)
    ax.set_axisbelow(True)


# ------------------------------------------------------------------------------------------------ S1 and S2
def draw_title(img, t):
    sh = shots()["_by"]["S1"]["overlay"]["title_card"]
    a = fade(t, sh["t"][0], sh["t"][1], sh["fade_s"])
    if a <= 0:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # a soft band behind the title, lower third: it ramps up over 130 px and is full strength behind the text
    for i in range(330):
        d.line([0, 1080 - 330 + i, W, 1080 - 330 + i], fill=(8, 10, 14, int(205 * a * min(1.0, i / 130) ** 1.3)))
    line1, line2 = "A vertical lab for alloy discovery,", "and its digital twin"
    text(d, (96, 890), line1, 58, INK, bold=True, anchor="ls", alpha=255 * a)
    text(d, (96, 962), line2, 58, INK, bold=True, anchor="ls", alpha=255 * a)
    text(d, (98, 1012), "A concept, shown in simulation", 26, INK2, anchor="ls", alpha=255 * a)
    img.alpha_composite(ov)


def draw_step(img, t):
    subs = shots()["_by"]["S2"]["subshots"]
    for i, s in enumerate(subs):
        if s["start"] <= t < s["end"]:
            a = fade(t, s["start"], s["end"], 0.3)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            label = s["label"].split("  ", 1)[1]
            w = max(tw(label, 40, True), 462) + 150       # wide enough for the step strip and its caption
            x0, y0 = 60, 880
            d.rounded_rectangle([x0, y0, x0 + w, y0 + 140], radius=18, fill=(10, 12, 16, int(200 * a)))
            d.ellipse([x0 + 26, y0 + 26, x0 + 90, y0 + 90], fill=rgba("#F2F4F7", 255 * a))
            text(d, (x0 + 58, y0 + 59), str(i + 1), 36, (20, 22, 26), bold=True, anchor="mm", alpha=255 * a)
            text(d, (x0 + 112, y0 + 60), label, 40, INK, bold=True, anchor="lm", alpha=255 * a)
            # the six-step strip
            for j in range(len(subs)):
                cx = x0 + 112 + j * 34
                on = j <= i
                d.rounded_rectangle([cx, y0 + 102, cx + 26, y0 + 110], radius=4,
                                    fill=rgba("#F2F4F7" if on else (90, 96, 106), 255 * a))
            text(d, (x0 + 112 + 6 * 34 + 8, y0 + 106), "one composition, sped up", 20, INK2, anchor="lm",
                 alpha=255 * a)
            img.alpha_composite(ov)
            return


# ------------------------------------------------------------------------------------------------ S3
S3_GROUPS = ["dose", "atomize", "sieve", "print", "prep", "edm", "tensile", "sem"]


def where(design, day):
    """('at'|'wait'|'done'|'before', group, label) for a design on a fractional day, from its visits."""
    s3 = data()["s3"]
    dz = next(x for x in s3["designs"] if x["design"] == design)
    if day < dz["start_day"]:
        return "before", None, "Proposed"
    if day >= dz["result_day"]:
        return "done", None, f"Measured: {dz['u']:.3f}"
    vis = [v for v in dz["visits"] if v["t0_day"] <= dz["result_day"] + 1e-6]
    for v in vis:
        if v["t0_day"] <= day < v["t1_day"]:
            return "at", v["group"], "At " + v["label"].split(" (")[0].split(",")[0]
    nxt = next((v for v in vis if v["t0_day"] > day), None)
    if nxt is None:
        return "wait", None, "Analysis"
    return "wait", nxt["group"], "Waiting for " + nxt["label"].split(" (")[0].split(",")[0]


def model_state(day):
    """the display model's prediction for both designs, easing from one fit to the next over 0.9 simulated days."""
    fits = data()["s3"]["model_fits"]
    ids = [str(x["design"]) for x in data()["s3"]["designs"]]
    cur = fits[0]["pred"]
    out = {i: (cur[i]["mean"], cur[i]["sd"]) for i in ids}
    for f in fits[1:]:
        u = ease((day - f["day"]) / 0.9)
        if u <= 0:
            break
        out = {i: (out[i][0] + (f["pred"][i]["mean"] - out[i][0]) * u, out[i][1] + (f["pred"][i]["sd"] - out[i][1]) * u)
               for i in ids}
    return out


def s3_chart(day):
    s3 = data()["s3"]
    designs = s3["designs"]
    ms = model_state(day)
    fig = plt.figure(figsize=(6.96, 2.5), dpi=100)
    fig.patch.set_alpha(0)
    ax = fig.add_axes([0.13, 0.22, 0.83, 0.70])
    style_axes(ax)
    ax.grid(axis="x", color="#2C333D", linewidth=0.8)
    ax.grid(axis="y", visible=False)
    t3 = s3["target_T3"]
    ax.axvline(t3, color="#C9CED6", lw=1.2, ls=(0, (4, 3)))
    ax.text(t3 + 0.006, 1.72, "T3", color="#C9CED6", fontsize=11, va="center")
    best = at(data()["labs"]["vertical"]["best_so_far"]["aluminum"], day)
    ax.axvline(best, color=AL, lw=1.0, alpha=0.6)
    ax.text(best - 0.006, -0.62, f"best {best:.3f}", color="#AAB2BD", fontsize=10, ha="right", va="center")
    for k, dz in enumerate(designs):
        y = 1 - k
        m, s = ms[str(dz["design"])]
        ax.plot([m - s, m + s], [y, y], color=AL, lw=7, alpha=0.45, solid_capstyle="round")
        ax.plot([m], [y], marker="o", ms=9, color=AL, mec="#10141B", mew=2)
        if day >= dz["result_day"]:
            a = min(1.0, (day - dz["result_day"]) / 0.4)
            ax.plot([dz["u"]], [y], marker="D", ms=10, color="#F2F4F7", mec="#10141B", mew=2, alpha=a)
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(-0.9, 1.9)
    ax.set_yticks([1, 0])
    ax.set_yticklabels(["A", "B"], fontsize=13, color="#E6E9EE", fontweight="bold")
    ax.set_xlabel("utility (higher is better)", color="#AAB2BD", fontsize=11, labelpad=2)
    return fig_to_img(fig)


def draw_s3(img, t):
    a = min(1.0, (t - 45.0) / 0.6, (70.0 - t) / 0.4 if t > 69.6 else 1.0)
    panel_bg(img, a)
    day = s3_day(t)
    D = data()
    s3, L = D["s3"], D["labs"]["vertical"]
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    x0, xr = PX + 40, W - 40
    text(d, (x0, 112), "THE DIGITAL TWIN  ·  AUTOMATED LAB", 20, INK2, bold=True)
    text(d, (x0, 142), f"Day {day:.0f}", 64, INK, bold=True)
    text(d, (xr, 160), "replay seed 11", 20, INK2, anchor="ra")
    text(d, (xr, 188), "aluminum campaign", 20, INK2, anchor="ra")
    # the two designs
    y = 248
    text(d, (x0, y), "PROPOSED NEXT", 18, INK3, bold=True)
    for k, dz in enumerate(s3["designs"]):
        cx = x0 + k * 348
        st, grp, label = where(dz["design"], day)
        box = [cx, y + 30, cx + 332, y + 160]
        d.rounded_rectangle(box, radius=14, fill=(28, 34, 44, 255), outline=(60, 68, 80, 255), width=2)
        d.ellipse([cx + 16, y + 46, cx + 54, y + 84], fill=rgba(AL))
        text(d, (cx + 35, y + 65), "AB"[k], 22, (12, 14, 18), bold=True, anchor="mm")
        nm = comp_name(dz["composition_wt_pct"])
        fs = 22
        while tw(nm, fs, True) > 250 and fs > 14:
            fs -= 1
        text(d, (cx + 68, y + 50), nm, fs, INK, bold=True)
        text(d, (cx + 68, y + 80), "wt%", 16, INK3)
        col = INK if st != "done" else (255, 255, 255)
        if st == "done":
            d.rounded_rectangle([cx + 14, y + 108, cx + 318, y + 146], radius=10, fill=rgba(AL, 70))
        text(d, (cx + 22, y + 127), label, 20, col, bold=(st == "done"), anchor="lm")
    # the queues
    y = 432
    text(d, (x0, y), "STATION QUEUES  (items waiting)", 18, INK3, bold=True)
    text(d, (xr, y), "busy, 7-day", 16, INK3, anchor="ra")
    groups = D["station_groups"]
    row_h = 34
    qmax = 6
    for i, g in enumerate(S3_GROUPS):
        ry = y + 34 + i * row_h
        lab = groups[g]["label"].replace("Sieve and powder QC", "Sieve, powder QC").replace(
            "Prep, density, heat treat", "Prep, heat treat")
        text(d, (x0, ry + 14), lab, 19, INK, anchor="lm")
        q = L["queue"][g][int(day)]
        bx = x0 + 230
        for j in range(qmax):
            fill = (210, 215, 222, 255) if j < q else (44, 50, 60, 255)
            d.rounded_rectangle([bx + j * 22, ry + 5, bx + j * 22 + 16, ry + 23], radius=4, fill=fill)
        if q > qmax:
            text(d, (bx + qmax * 22 + 4, ry + 14), f"+{q - qmax}", 16, INK2, anchor="lm")
        for k, dz in enumerate(s3["designs"]):
            st, grp, _ = where(dz["design"], day)
            if grp == g:
                cx = bx + 170 + k * 44
                fill = rgba(AL) if st == "at" else (28, 34, 44, 255)
                d.ellipse([cx, ry + 1, cx + 28, ry + 29], fill=fill, outline=rgba(AL), width=3)
                text(d, (cx + 14, ry + 15), "AB"[k], 16, (12, 14, 18) if st == "at" else INK, bold=True, anchor="mm")
        busy = at(L["busy_pct_7d"][g], day)
        text(d, (xr, ry + 14), f"{busy:.0f} %", 19, INK2, anchor="rm")
    text(d, (x0 + 230, y + 34 + 8 * row_h + 6), "letters: where A and B are (filled: at it; ring: waiting)", 15,
         INK3)
    # the display model
    y = 772
    text(d, (x0, y), "PREDICTED UTILITY ± 1 SD, THEN MEASURED", 18, INK3, bold=True)
    img.alpha_composite(ov)
    ch = s3_chart(day)
    img.alpha_composite(ch, (PX + 24, y + 22))
    d2 = ImageDraw.Draw(img)
    text(d2, (x0, 1034), "Display model: a GP fitted to this run's results so far.", 15, INK3)
    text(d2, (x0, 1054), "The heuristic proposing them keeps no model. All simulated.", 15, INK3)


# ------------------------------------------------------------------------------------------------ S4
YL = {"aluminum": (0.35, 0.82), "copper": (0.55, 0.78)}


def s4_chart(fam, day):
    D = data()
    x = np.arange(len(D["labs"]["vertical"]["best_so_far"][fam]))
    n = int(math.floor(day)) + 1
    fig = plt.figure(figsize=(6.96, 2.86), dpi=100)
    fig.patch.set_alpha(0)
    ax = fig.add_axes([0.105, 0.14, 0.75, 0.80])
    style_axes(ax)
    lo, hi = YL[fam]
    T = D["targets"]
    for tn in ("T1", "T2", "T3"):
        v = T[tn][fam]
        if lo < v < hi:
            ax.axhline(v, color="#6B7480", lw=0.9, ls=(0, (2, 3)))
            ax.text(1105, v, tn, color="#8C95A1", fontsize=10, va="center")
    m = D["labs"]["vertical"]["milestones"]
    for key, lab, dy in (("facility_ready", "room ready", 0.16), ("robot_cell_online", "robot cell", 0.06)):
        md = m.get(key)
        if md is not None and day >= md:
            ax.axvline(md, color="#59626E", lw=0.9)
            if fam != "aluminum":
                continue                       # named once, on the top chart
            ax.text(md + 8, lo + (hi - lo) * dy, f"{lab}, day {md:.0f}", color="#8C95A1", fontsize=9.5,
                    va="center", bbox=dict(boxstyle="square,pad=0.15", fc="#10141B", ec="none", alpha=0.85))
    for lab, col, ls in (("conventional", CONV, (0, (5, 3))), ("vertical", FAM[fam], "-")):
        B = D["band"][lab]["best_so_far"][fam]
        p10, p90 = np.array(B["p10"][:n]), np.array(B["p90"][:n])
        ax.fill_between(x[:n], p10, p90, color=col, alpha=0.16 if lab == "vertical" else 0.14, lw=0, step="post")
        y = np.array(D["labs"][lab]["best_so_far"][fam][:n])
        ax.step(x[:n], y, where="post", color=col, lw=2.2, ls=ls)
        if n > 1:
            ax.plot([x[n - 1]], [y[-1]], marker="o", ms=6, color=col, mec="#10141B", mew=1.5)
        tkey = f"{fam}_T1"
        td = D["labs"][lab]["milestones"].get(tkey)
        if td is not None and day >= td:
            ax.plot([td], [T["T1"][fam]], marker="o", ms=8, mfc="none", mec=col, mew=2)
    ax.axvline(min(day, 1095), color="#E6E9EE", lw=0.8, alpha=0.35)
    ax.set_xlim(0, 1095)
    ax.set_ylim(lo, hi)
    ax.set_xticks([0, 365, 730, 1095])
    ax.set_xticklabels(["day 0", "year 1", "year 2", "year 3"])
    return fig_to_img(fig)


def draw_s4(img, t):
    a = min(1.0, (t - 70.0) / 0.5, (115.0 - t) / 0.4 if t > 114.6 else 1.0)
    panel_bg(img, a)
    day = s4_day(t)
    D = data()
    V, C = D["labs"]["vertical"], D["labs"]["conventional"]
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    x0, xr = PX + 40, W - 40
    text(d, (x0, 112), "THE DIGITAL TWIN  ·  THREE SIMULATED YEARS", 20, INK2, bold=True)
    yr = int(day // 365) + 1 if day < 1095 else 3
    mo = int((day % 365) // 30.4) + 1 if day < 1095 else 12
    text(d, (x0, 142), f"Day {day:,.0f}", 64, INK, bold=True)
    text(d, (xr, 160), f"year {yr}, month {mo}", 22, INK2, anchor="ra")
    text(d, (xr, 190), "lines: seed 11   bands: 16 seeds", 17, INK3, anchor="ra")
    # legend (identity never by color alone: the conventional lab is gray and dashed)
    ly = 238
    d.line([x0, ly + 10, x0 + 36, ly + 10], fill=rgba(AL), width=4)
    d.line([x0 + 40, ly + 10, x0 + 76, ly + 10], fill=rgba(CU), width=4)
    text(d, (x0 + 86, ly + 10), "automated (vertical) lab", 19, INK, anchor="lm")
    for k in range(4):
        d.line([x0 + 330 + k * 10, ly + 10, x0 + 336 + k * 10, ly + 10], fill=rgba(CONV), width=4)
    text(d, (x0 + 378, ly + 10), "conventional lab", 19, INK, anchor="lm")
    for k, fam in enumerate(("aluminum", "copper")):
        y = 276 + k * 298
        text(d, (x0, y), f"{fam.upper()}: BEST NEW ALLOY (UTILITY)", 17, INK3, bold=True)
    img.alpha_composite(ov)
    for k, fam in enumerate(("aluminum", "copper")):
        img.alpha_composite(s4_chart(fam, day), (PX + 16, 296 + k * 298))
    d = ImageDraw.Draw(img)
    # counters
    y = 880
    tiles = [("ALLOYS TESTED", f"{at(V['alloys_tested']['total'], day):,.0f}", f"{at(C['alloys_tested']['total'], day):,.0f}"),
             ("SPEND", fmt_usd(at(V['spend_usd']['total'], day)), fmt_usd(at(C['spend_usd']['total'], day)))]
    for k, (lab, va, vc) in enumerate(tiles):
        tx = x0 + k * 230
        text(d, (tx, y), lab, 16, INK3, bold=True)
        text(d, (tx, y + 26), va, 34, INK, bold=True)
        text(d, (tx, y + 70), f"conventional {vc}", 17, INK2)
    bx = x0 + 460
    text(d, (bx, y), "BUSY (AUTOMATED, 7-DAY)", 16, INK3, bold=True)
    for k, (g, lab) in enumerate((("atomize", "atomize"), ("print", "print"), ("tensile", "tensile"),
                                  ("robot", "robot cell"))):
        ry = y + 28 + k * 24
        v = at(V["busy_pct_7d"][g], day)
        text(d, (bx, ry + 8), lab, 15, INK2, anchor="lm")
        d.rounded_rectangle([bx + 84, ry + 2, bx + 84 + 120, ry + 14], radius=4, fill=(44, 50, 60, 255))
        if v > 0.5:
            d.rounded_rectangle([bx + 84, ry + 2, bx + 84 + max(6, 1.2 * min(v, 100)), ry + 14], radius=4,
                                fill=(210, 215, 222, 255))
        text(d, (bx + 212, ry + 8), f"{v:.0f}%", 15, INK2, anchor="lm")
    text(d, (x0, 1012), "All simulated: round 6c rows (tier 1b), heuristic (Al) and funnel (Cu),", 15, INK3)
    text(d, (x0, 1032), "generous stock, 16 seeds per lab. Spend includes the automated lab's build-out;", 15, INK3)
    text(d, (x0, 1052), "the conventional lab's equipment already exists.", 15, INK3)


# ------------------------------------------------------------------------------------------------ S5
def headline():
    D = data()
    bv, bc = D["band"]["vertical"], D["band"]["conventional"]
    n = len(D["rows"]["seeds"])
    tv, tc = bv["targets_by_day_1095"]["copper_T3"], bc["targets_by_day_1095"]["copper_T3"]
    return [
        (f"{bv['at_day_1096']['alloys_tested_median']:,.0f}  vs  {bc['at_day_1096']['alloys_tested_median']:,.0f}",
         "new alloys tested by day 1,096", f"median of {n} seeds per lab"),
        (f"{tv['seeds_reached']} of {tv['of']}  vs  {tc['seeds_reached']} of {tc['of']}",
         "seeds reaching copper's three-quarter target (T3) by year 3",
         f"automated median: day {tv['median_day']:.0f}; conventional: not by day 1,095"),
        (f"{fmt_usd(bv['at_day_1096']['money_median_usd'])}  vs  {fmt_usd(bc['at_day_1096']['money_median_usd'])}",
         "money spent by day 1,096",
         f"median of {n} seeds; the automated lab's includes its build-out"),
    ]


def draw_s5(img, t):
    if t < 130.5:
        a = min(1.0, (t - 115.0) / 0.6, (130.5 - t) / 0.4)
        panel_bg(img, a)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        x0 = PX + 40
        A = 255 * a
        text(d, (x0, 112), "WHAT THE SIMULATION FOUND", 20, INK2, bold=True, alpha=A)
        text(d, (x0, 142), "Three simulated years", 44, INK, bold=True, alpha=A)
        text(d, (x0, 200), "automated (vertical) lab  vs  conventional lab", 20, INK2, alpha=A)
        for k, (big, what, how) in enumerate(headline()):
            y = 280 + k * 220
            d.line([x0, y - 22, W - 40, y - 22], fill=(60, 68, 80, int(A)), width=1)
            text(d, (x0, y), big, 50, INK, bold=True, alpha=A)
            text(d, (x0, y + 74), what, 21, INK, alpha=A)
            text(d, (x0, y + 106), how, 18, INK2, alpha=A)
        text(d, (x0, 966), "Both labs: heuristic (Al) and funnel (Cu) policy, generous stock,", 16, INK3, alpha=A)
        text(d, (x0, 988), "16 seeds each. Round 6c rows (tier 1b, five-year runs), read at", 16, INK3, alpha=A)
        text(d, (x0, 1010), "three years. All results simulated.", 16, INK3, alpha=A)
        img.alpha_composite(ov)
    else:
        a = min(1.0, (t - 130.5) / 0.6)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.rectangle([0, 0, W, H], fill=(12, 14, 19, int(236 * a)))
        A = 255 * a
        text(d, (W / 2, 420), "A vertical lab for alloy discovery, and its digital twin", 44, INK, bold=True,
             anchor="mm", alpha=A)
        text(d, (W / 2, 540), "github.com/vertical-cloud-lab/byu-vcl", 40, INK, anchor="mm", alpha=A)
        text(d, (W / 2, 600), "vertical-lab/video-dec18", 26, INK2, anchor="mm", alpha=A)
        text(d, (W / 2, 720), "All results simulated", 40, INK, bold=True, anchor="mm", alpha=A)
        img.alpha_composite(ov)


# ------------------------------------------------------------------------------------------------ frames
def frame(n: int) -> Image.Image:
    t = n / FPS
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t < 10.0:
        draw_title(img, t)
    elif t < 45.0:
        draw_step(img, t)
    elif t < 70.0:
        draw_s3(img, t)
    elif t < 115.0:
        draw_s4(img, t)
    else:
        draw_s5(img, t)
    simulated_tag(img)
    return img


def save(n, path):
    frame(n).save(path, optimize=False)


def _worker(args):
    a, b, outdir = args
    for n in range(a, b):
        save(n, Path(outdir) / f"panel_{n:05d}.png")
    return b - a


SAMPLES = {   # S3 start, S4 at days 60, 365, 730, 1095, S5
    "s3_start": 45.0 + 1.0,
    "s4_day060": None, "s4_day365": None, "s4_day730": None, "s4_day1095": None,
    "s5_card": 122.0,
}


def t_for_s4_day(day):
    m = shots()["day_map"]["S4"]
    t0, t1 = m["t"]
    d1 = m["day"][1]
    u = math.log(1 + day * (math.exp(3) - 1) / d1) / 3
    return t0 + u * (t1 - t0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frame", type=int)
    ap.add_argument("--out")
    ap.add_argument("--frames", help="a-b, inclusive")
    ap.add_argument("--outdir")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--samples", action="store_true")
    a = ap.parse_args()
    if a.frame is not None:
        save(a.frame, a.out or f"panel_{a.frame:05d}.png")
    elif a.frames:
        lo, hi = map(int, a.frames.split("-"))
        Path(a.outdir).mkdir(parents=True, exist_ok=True)
        chunks, step = [], max(1, (hi - lo + 1) // (a.workers * 8) or 1)
        for s in range(lo, hi + 1, step):
            chunks.append((s, min(hi + 1, s + step), a.outdir))
        if a.workers > 1:
            from multiprocessing import Pool
            with Pool(a.workers) as p:
                done = sum(p.imap_unordered(_worker, chunks))
        else:
            done = sum(map(_worker, chunks))
        print(f"{done} panels -> {a.outdir}")
    elif a.samples:
        out = HERE / "samples"
        out.mkdir(exist_ok=True)
        for name, t in SAMPLES.items():
            if t is None:
                t = t_for_s4_day(float(name.split("day")[1]))
            n = int(round(t * FPS))
            p = out / f"panel_{name}_f{n:05d}.png"
            save(n, p)
            print(p.name)
    else:
        ap.print_help()
        sys.exit(2)


if __name__ == "__main__":
    main()
