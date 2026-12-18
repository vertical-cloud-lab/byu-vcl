"""Y2, Y3 and C1's overlays drawn from numbers_v3.json (issue 577, note 4): v2's count panel, the two best-so-far
charts, the policy chart and the number cards, at v2's times and in v2's layout, with every number, curve and title
read from that one file. Drop new twin numbers into numbers_v3.json (numbers_v3.py builds it; ``--check`` validates
it) and re-run compose_v3.py: nothing else needs to change. With v2's numbers in the file the frames are v2's.

``overlay(t2)`` takes v2's time (these shots are played 1:1 from v2, timemap_v3.py).
"""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
V2 = HERE.parent / "video-dec18-v2"
for _p in (str(V2), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import gfx_v2 as G  # noqa: E402
from gfx_v2 import AUTO, BG, CONV, INK, INK2, INK3, W, Canvas, fade, ramp  # noqa: E402
import graphics_v2 as G2  # noqa: E402
import network_v2 as NW  # noqa: E402

PX0, PX1 = G2.PX0, G2.PX1


@lru_cache(maxsize=1)
def N():
    return json.loads((HERE / "numbers_v3.json").read_text())


def _counts():
    return {k: float(v) for k, v in N()["counts"]["nodes"].items() if isinstance(v, (int, float))}


@lru_cache(maxsize=1)
def counts_img():
    return NW.draw_inset(active=None, counts=_counts(), w=744, h=266)


def count_panel(c: Canvas, t):
    a = fade(t, 128.6, 135.0, 0.35)
    if a <= 0:
        return
    x0, y0 = W - 24 - 744, 116
    c.paste(counts_img(), x0, y0, a=a)
    cn = _counts()
    calls = N()["counts"]["callouts"]
    windows = ((129.3, 132.1), (132.2, 135.0))
    for (t0, t1), call in zip(windows, calls):
        aa = fade(t, t0, t1, 0.25) * a
        if aa <= 0:
            continue
        v = cn.get(call["node"], 0.0) * float(call.get("scale", 1.0))
        val = f"{v:,.0f} {call['unit']}"
        c.rect(x0, y0 + 282, W - 24, y0 + 282 + 264, fill=(*BG, 255), r=14, a=0.88 * aa)
        c.text(x0 + 28, y0 + 282 + 70, call["head"], 56, INK2, "Semibold", anchor="ls", a=aa)
        c.text(x0 + 28, y0 + 282 + 168, val, 80, INK, "Bold", anchor="ls", a=aa)
        c.text(x0 + 28, y0 + 282 + 236, call.get("period", "in 3 years"), 56, INK2, "Semibold", anchor="ls", a=aa)


@lru_cache(maxsize=8)
def _curve(lab, metal):
    b = N()["best"]["labs"][lab][metal]
    f = lambda v: np.array([np.nan if (x is None or x <= 0) else float(x) for x in v])   # noqa: E731
    return f(b["p50"]), f(b["p25"]), f(b["p75"])


# v2's draw times (the narration is v2's): aluminum, then copper from 141.5 s
BEST_SWITCH = G2.BEST_SWITCH
DRAW = {"aluminum": ((135.6, 137.8), (138.0, 140.2)), "copper": ((141.9, 143.9), (144.0, 146.0))}


def best_chart(c: Canvas, t):
    a = fade(t, 135.0, 147.5, 0.4)
    if a <= 0:
        return
    best = N()["best"]
    for xx in range(PX0 + 62, PX0 + 140, 28):
        c.line([(xx, 246), (xx + 14, 246)], INK2, width=3, a=a)
    c.text(PX0 + 158, 265, "hardest target", 56, INK2, anchor="ls", a=a)
    x0, x1, y0, y1 = PX0 + 70, PX1 - 60, 330, 820
    X = lambda d: x0 + (x1 - x0) * d / 1095.0                 # noqa: E731
    c.line([(x0, y1), (x1, y1)], INK3, width=2, a=a)
    for k, lab in ((1, "1 yr"), (2, "2 yr"), (3, "3 yr")):
        c.line([(X(365 * k), y1), (X(365 * k), y1 + 14)], INK3, width=2, a=a)
        c.text(X(365 * k), y1 + 76, lab, 56, INK2, anchor="ms" if k < 3 else "rs", a=a)
    c.text(PX0 + 60, 965, f"Bands: middle 8 of {best['runs']} runs", 56, INK2, anchor="ls", a=a)
    c.text(PX0 + 60, 1045, f"Lines: median of {best['runs']} runs", 56, INK2, anchor="ls", a=a)
    for k, metal in enumerate(("aluminum", "copper")):
        m = best["metals"][metal]
        ak = a * ((1.0 - ramp(t, BEST_SWITCH - 0.3, BEST_SWITCH)) if k == 0 else ramp(t, BEST_SWITCH, BEST_SWITCH + 0.3))
        if ak <= 0:
            continue
        lo, hi = m["y"]
        _best_content(c, t, ak, metal, m["title"], lo, hi, DRAW[metal][0], DRAW[metal][1], X, x1, y0, y1)


def _best_content(c, t, a, metal, title, lo, hi, draw_auto, draw_conv, X, x1, y0, y1):
    Y = lambda v: y1 - (y1 - y0) * (min(v, hi) - lo) / (hi - lo)   # noqa: E731
    c.text(PX0 + 60, 185, title, 64, INK, "Bold", anchor="ls", a=a)
    t3 = N()["targets"]["T3"][metal]
    for xx in np.arange(X(0), x1, 28):
        c.line([(xx, Y(t3)), (min(x1, xx + 14), Y(t3))], INK2, width=3, a=a)
    shown = []
    for lab, col, (ta, tb), name in (("automated", AUTO, draw_auto, "Automated"),
                                     ("conventional", CONV, draw_conv, "Conventional")):
        prog = ramp(t, ta, tb)
        if prog > 0:
            line, q25, q75 = _curve(lab, metal)
            d0 = int(np.argmax(np.nan_to_num(line, nan=0.0) >= lo))
            shown.append((lab, col, tb, name, line, q25, q75, max(d0 + 2, int(d0 + (1095 - d0) * prog))))
    for lab, col, tb, name, line, q25, q75, n in shown:
        days = [d for d in range(n + 1) if q25[d] >= lo and not np.isnan(q75[d])]
        if len(days) > 1:
            top = [(X(d), Y(q75[d])) for d in days]
            bot = [(X(d), Y(q25[d])) for d in days]
            c.poly(top + bot[::-1], col, a=a * 0.28)
    for lab, col, tb, name, line, q25, q75, n in shown:
        pts = [(X(d), Y(line[d])) for d in range(n + 1) if line[d] >= lo]
        if len(pts) > 1:
            c.line(pts, col, width=5, a=a)
    for lab, col, tb, name, line, q25, q75, n in shown:
        al = a * ramp(t, tb - 0.4, tb)
        yl = Y(line[1095]) - 30 if lab == "automated" else Y(min(q25[1095], line[1095])) + 80
        w = c.text_w(name, 56, "Bold")
        c.rect(x1 - w - 72, yl - 40, x1 - w - 44, yl - 12, fill=col, r=4, a=al)
        c.text(x1, yl, name, 56, INK, "Bold", anchor="rs", a=al)


def policy_chart(c: Canvas, t):
    a = fade(t, 147.5, 155.1, 0.35)
    if a <= 0:
        return
    pol = N()["policy"]
    c.text(PX0 + 60, 185, pol["title"][0], 64, INK, "Bold", anchor="ls", a=a)
    c.text(PX0 + 60, 265, pol["title"][1], 64, INK, "Bold", anchor="ls", a=a)
    c.text(PX0 + 60, 345, pol["subtitle"], 56, INK2, anchor="ls", a=a)
    x0, x1 = PX0 + 70, PX1 - 70
    dmax = float(pol.get("axis_max_days", 500))
    X = lambda d: x0 + (x1 - x0) * d / dmax                 # noqa: E731
    yax = 940
    c.line([(x0, yax), (x1, yax)], INK3, width=2, a=a)
    for d in np.linspace(0, dmax, 6):
        c.line([(X(d), yax), (X(d), yax + 14)], INK3, width=2, a=a)
    c.text(X(0), yax + 76, "0", 56, INK2, anchor="ms", a=a)
    c.text(X(dmax), yax + 76, f"{dmax:.0f} days", 56, INK2, anchor="rs", a=a)
    for (t0, col, y), row in zip(((148.0, INK, 500), (149.4, INK3, 750)), pol["rows"]):
        aa = a * ramp(t, t0, t0 + 0.5)
        if aa <= 0:
            continue
        m, q25, q75 = row["median"], row.get("q25"), row.get("q75")
        c.text(x1, y - 70, row["name"], 56, INK, "Bold", anchor="rs", a=aa)
        if q25 is not None and q75 is not None:
            c.line([(X(q25), y), (X(min(q75, dmax)), y)], col, width=10, a=aa * 0.6)
        c.circle(X(min(m, dmax)), y, 16, fill=col, outline=BG, width=3, a=aa)
        c.text(min(X(m) + 30, x1 - 10), y + 80, f"{m:.0f} days", 56, INK, "Semibold",
               anchor="ms" if X(m) + 200 < x1 else "rs", a=aa)
    ref = pol.get("reference")
    if ref:
        hm = ref["median"]
        ah = a * ramp(t, 150.8, 151.3)
        for yy in range(420, yax, 22):
            c.line([(X(hm), yy), (X(hm), yy + 11)], INK3, width=3, a=ah)
        c.text(X(hm) + 14, yax - 24, f"{ref['name']}: {hm:.0f} days", 56, INK2, anchor="ls", a=ah)


def number_cards(c: Canvas, t):
    a = fade(t, 154.7, 166.4, 0.4)
    if a <= 0:
        return
    windows = ((155.1, 158.25), (158.3, 162.0), (162.1, 166.3))
    for (t0, t1), card in zip(windows, N()["cards"]):
        aa = a * fade(t, t0, t1, 0.3)
        if aa <= 0:
            continue
        cap = card["caption"]
        c.text(PX0 + 60, 185, cap[0], 64, INK, "Bold", anchor="ls", a=aa)
        c.text(PX0 + 60, 265, cap[1], 64, INK, "Bold", anchor="ls", a=aa)
        for k, (lab, col, key) in enumerate((("Automated lab", AUTO, "automated"),
                                             ("Conventional lab", CONV, "conventional"))):
            v, sub = card[key]["value"], card[key].get("sub", "")
            y = 350 + 330 * k
            c.rect(PX0 + 60, y + 4, PX0 + 92, y + 36, fill=col, r=4, a=aa)
            c.text(PX0 + 112, y + 36, lab, 56, INK, "Semibold", anchor="ls", a=aa)
            c.text(PX0 + 60, y + 170, v, 120, INK, "Bold", anchor="ls", a=aa)
            if sub:
                c.text(PX0 + 60, y + 240, sub, 56, INK2, anchor="ls", a=aa)
        c.text(PX0 + 60, 1040, N().get("cards_footer", ""), 56, INK2, anchor="ls", a=aa)


def overlay(t: float):
    """v2's overlay at v2's t for Y1-C2, the numbers from numbers_v3.json."""
    s = G2.shot_at(t)
    c = Canvas()
    if s in ("Y1", "Y2"):
        G2.day_counter(c, t, a=fade(t, 120.8, 134.9, 0.3))
    if s in ("Y2", "Y3", "C1", "C2"):
        G2.right_panel(c, t)
    if s == "Y2":
        count_panel(c, t)
        best_chart(c, t)
    if s == "Y3":
        policy_chart(c, t)
    if s in ("Y3", "C1"):
        number_cards(c, t)
    if s in ("C1", "C2"):
        G2.end_card(c, t)
    G.tag(c, "Simulated", a=ramp(t, 120.5, 121.1) if t >= 120.5 else 1.0)
    return c.image()


def check_same_as_v2(times=(130.0, 133.5, 137.0, 140.0, 143.0, 146.0, 149.0, 152.0, 156.5, 160.0, 164.0)):
    """With v2's numbers in numbers_v3.json, these overlays must match v2's pixel for pixel (max abs difference)."""
    out = {}
    for t in times:
        a = np.asarray(overlay(t), int)
        b = np.asarray(G2.overlay(t), int)
        out[t] = int(np.abs(a - b).max())
    return out


if __name__ == "__main__":
    print(check_same_as_v2())
