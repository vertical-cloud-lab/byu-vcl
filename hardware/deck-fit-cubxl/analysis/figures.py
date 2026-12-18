#!/usr/bin/env python3
"""Explanatory figures for the deck-fit work (issue #354):

  img/key_section.png   today's 3-dot key and the v3 key in a 10.5 mm slot of the 9.0 mm deck, cut
                        across the slot through the barbs: where the free lift is, and how v3 takes
                        it out.
  img/plan_stance.png   both parts on the deck's slot grid from above: their keys on one line (the
                        roll axis), and the stance ear's key in the next column.

The key outlines are drawn from the parameters (today's from the capper v2 params.json at ba2cc23,
v3's from ../cad/build_v3.py), not from meshes.

    python analysis/figures.py
"""
from __future__ import annotations

import math
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon as MplPolygon, Rectangle, FancyBboxPatch  # noqa: E402
from shapely.geometry import Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cad"))
import build_v3 as B  # noqa: E402

INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE, AQUA, YELLOW, MAGENTA = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"
DECK = "#d9d9d9"
DECK_T, SLOT_W = 9.0, 10.5

# today's 3-dot key (capper v2 params at ba2cc23, pill widened to 10.4 with a 45-degree flare). As built,
# its ramp starts at min(barb_top, arm_top) = -8.9 and ends at the tip, -8.85 - 0.85 / tan(30 deg), so
# it runs at 30.9 degrees from vertical (see analysis/wobble_model.py, LATCH_NOW)
_ZTIP = -8.85 - 0.85 / math.tan(math.radians(30.0))
TODAY = dict(pill_w=10.4, flare_to=9.8, pill_bottom=-5.7, rigid_bottom=-6.0, spine_half=1.3, key_bottom=-15.0,
             arm_t=1.3, arm_out=4.9, arm_top=-8.9, barb_top=-8.9,
             ramp_deg=math.degrees(math.atan(0.85 / (-8.9 - _ZTIP))), barb_u=0.85, barb_flat=0.25, lead_deg=30.0)


def key_section(k, spring=None, push_in=0.0):
    """Shapely outline of a key cut across the slot through its barbs (x, z). push_in: the barbs
    and arms drawn moved in by this much (mm), as the slot's edge holds them when seated."""
    hx = k["pill_w"] / 2
    rb = k["pill_bottom"]
    parts = [box(-hx, rb, hx, 0.0)]
    if "flare_to" in k:          # 3-dot key: 45-degree flare from 10.4 to 9.8, then the 9.8 chamfer
        hf = k["flare_to"] / 2
        top_w, zc = hf, k["rigid_bottom"]
        parts.append(Polygon([(-hx, rb), (hx, rb), (hf, zc), (-hf, zc)]))
    else:
        top_w, zc = hx, rb
    sh = k["spine_half"]
    zt = zc - (top_w - sh)
    parts.append(Polygon([(-top_w, zc), (top_w, zc), (sh, zt), (-sh, zt)]))
    parts.append(box(-sh, k["key_bottom"], sh, zt))
    out = unary_union(parts)
    if spring:
        gx0, gx1, gb = spring
        out = out.difference(box(gx0, gb, gx1, 0.5))
    arms = [unary_union([box(min(s * (k["arm_out"] - k["arm_t"]), s * k["arm_out"]), k["key_bottom"],
                             max(s * (k["arm_out"] - k["arm_t"]), s * k["arm_out"]), k["arm_top"]),
                         barb(k, s)]) for s in (1, -1)]
    if push_in:
        from shapely.affinity import translate
        arms = [translate(arms[0], -push_in, 0), translate(arms[1], push_in, 0)]
    return unary_union([out] + arms)


def barb(k, s=1, dx=0.0):
    ao = k["arm_out"]
    ta, tl = math.tan(math.radians(k["ramp_deg"])), math.tan(math.radians(k["lead_deg"]))
    z_tip = k["barb_top"] - k["barb_u"] / ta
    z_flat = z_tip - k["barb_flat"]
    z_bot = z_flat - k["barb_u"] / tl
    return Polygon([(s * (ao - 0.3) + dx, min(k["barb_top"] + 0.3, k["arm_top"])), (s * ao + dx, k["barb_top"]),
                    (s * (ao + k["barb_u"]) + dx, z_tip), (s * (ao + k["barb_u"]) + dx, z_flat), (s * ao + dx, z_bot),
                    (s * (ao - 0.3) + dx, z_bot)])


def ramp_meets_edge(k):
    ta = math.tan(math.radians(k["ramp_deg"]))
    return k["barb_top"] - (SLOT_W / 2 - k["arm_out"]) / ta


def draw_poly(ax, g, **kw):
    geoms = getattr(g, "geoms", [g])
    for gg in geoms:
        ax.add_patch(MplPolygon(list(gg.exterior.coords), closed=True, **kw))


def fig_section():
    v3 = {**B.P}
    seat = B.latch_numbers(v3)["seated_deflection"]
    k_arm = 9.18            # N/mm per arm at the barb, fea/fea_v3_results.json
    pull = 2 * k_arm * seat * math.tan(math.radians(v3["ramp_deg"]))
    fig, axes = plt.subplots(2, 2, figsize=(11, 10.5), gridspec_kw=dict(height_ratios=[1.25, 1]))
    cases = [("Today: the 3-dot key (v2_1 latch), seated", TODAY, None, ORANGE, 0.0),
             ("v3 key, seated: the latch pulls down", v3,
              (v3["spring_gap_x"][0], v3["spring_gap_x"][1], v3["spring_gap_bottom"]), AQUA, seat)]
    for col_i, (title, k, spring, col, push) in enumerate(cases):
        ax, zx = axes[0, col_i], axes[1, col_i]
        sec = key_section(k, spring, push_in=push)
        ax.add_patch(Rectangle((-12, 0.0), 24, 3.2, facecolor="#f2f2f2", edgecolor=INK2, hatch="///", lw=0.8))
        ax.text(0, 1.6, "part (glued to the key's nub)", ha="center", va="center", fontsize=9, color=INK,
                bbox=dict(facecolor="#f2f2f2", edgecolor="none", pad=1))
        for x0 in (-12, SLOT_W / 2):
            ax.add_patch(Rectangle((x0, -DECK_T), 12 - SLOT_W / 2, DECK_T, facecolor=DECK, edgecolor=INK2, lw=0.8))
        ax.text(-8.6, -6.6, "deck\n9.0 mm\n(Ben)", ha="center", va="center", fontsize=9, color=INK)
        ax.text(-8.6, -2.0, "slot 10.5,\npill 10.4:\n0.05 a side", ha="center", va="center", fontsize=8.5, color=INK)
        draw_poly(ax, sec, facecolor=col, edgecolor=INK, lw=0.8, alpha=0.9)
        ax.add_patch(Rectangle((4.3, -11.0), 3.0, 3.0, facecolor="none", edgecolor=INK, lw=0.8, ls="--"))
        ax.text(7.5, -11.4, "zoom below", fontsize=8, color=INK2, va="top")
        if spring:   # the side spring's bump sits at the pill's middle, not in this cut: dashed
            hx, bh = k["pill_w"] / 2, k["bump_h"]
            z0, z1 = k["bump_z"]
            ax.plot([hx, hx + bh, hx + bh, hx], [z0, z0 + k["bump_lead"], z1 - 0.2, z1], ls="--", color=INK, lw=1)
            ax.text(8.6, -3.2, "side spring\n0.65 mm beam,\n0.22 mm bump\n(dashed: at the\npill's middle)",
                    ha="center", va="center", fontsize=8.5, color=INK)
        ax.set_title(title, fontsize=10.5, color=INK)
        ax.set_xlim(-12, 12)
        ax.set_ylim(-16, 4)
        # zoom on the barb and the slot's bottom edge
        zx.add_patch(Rectangle((SLOT_W / 2, -DECK_T), 3, DECK_T, facecolor=DECK, edgecolor=INK2, lw=0.8))
        zx.text(6.5, -8.5, "deck", ha="center", va="center", fontsize=9, color=INK)
        draw_poly(zx, sec, facecolor=col, edgecolor=INK, lw=0.8, alpha=0.9)
        zc = ramp_meets_edge(k)
        if zc < -DECK_T:
            zx.annotate("", xy=(SLOT_W / 2 + 0.06, zc), xytext=(SLOT_W / 2 + 0.06, -DECK_T),
                        arrowprops=dict(arrowstyle="<->", color=INK, lw=1.2, shrinkA=0, shrinkB=0))
            zx.text(5.95, -9.35, f"{-DECK_T - zc:.2f} mm of free lift:\nthe ramp meets the\nslot edge {-zc:.2f} mm\n"
                    "down, below the deck", fontsize=8.5, color=INK, va="top")
        else:
            b0 = barb(k, 1)
            zx.plot(*b0.exterior.xy, color=INK, lw=0.9, ls="--")
            zx.text(5.95, -9.35, f"the edge holds the barb\n{seat:.2f} mm in (dashed: free),\nso the arms pull the key\n"
                    f"down, {pull:.1f} N a key (FEA)", fontsize=8.5, color=INK, va="top")
        zx.set_xlim(4.3, 7.3)
        zx.set_ylim(-11.0, -8.0)
        zx.set_title("zoom: barb and the deck's bottom edge", fontsize=9.5, color=INK)
        for a in (ax, zx):
            a.set_aspect("equal")
            a.tick_params(colors=INK2)
            for sp in ("top", "right"):
                a.spines[sp].set_visible(False)
            a.set_xlabel("across the slot (mm)", color=INK)
    for a in axes[:, 0]:
        a.set_ylabel("height, deck top = 0 (mm)", color=INK)
    fig.text(0.01, 0.005, "Cut across the slot through the barbs. Drawn from the parameters: capper v2 params.json "
             "(ba2cc23) and cad/build_v3.py; v3 arm stiffness from fea/run_fea_v3.py.", fontsize=8, color=INK2)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(HERE.parent / "img" / "key_section.png", dpi=150)


def fig_plan():
    """Plan view: deck slots, each part's footprint and keys, the roll axis, the ear."""
    import numpy as np
    sys.path.insert(0, str(HERE))
    fig, axes = plt.subplots(1, 2, figsize=(11, 8.2), gridspec_kw=dict(width_ratios=[1, 1]))
    p = B.P
    # tip rack, in its own frame: footprint x 0..21, y 0..138; keys at (10.13, 34.87), (10.13, 124.87)
    ax = axes[0]
    kx = p["tip_key_x"]
    ky = p["tip_key_y"]
    cols = [kx + c * 25.0 for c in (-1, 0, 1, 2)]
    rows = [ky[0] + r * 45.0 for r in (-1, 0, 1, 2, 3)]
    _slots(ax, cols, rows)
    ax.add_patch(Rectangle((0, 0), 21, 138, facecolor=BLUE, alpha=0.18, edgecolor=BLUE, lw=2))
    ax.text(-3, 100, "tip rack\n21 x 138 mm,\n66 mm tall", ha="right", va="center", fontsize=9, color=INK,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5))
    _keys(ax, [(kx, y) for y in ky], ORANGE)
    ax.plot([kx, kx], [-20, 165], color=INK, lw=1.2, ls="--")
    ax.text(kx - 1.5, -18, "roll axis: both keys\non one line", ha="right", va="bottom", fontsize=8.5, color=INK,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5))
    e, (ex, ey) = B.build_ear_tiprack(+1)
    bb = e.val().BoundingBox()
    ax.add_patch(Rectangle((bb.xmin, bb.ymin), bb.xmax - bb.xmin, bb.ymax - bb.ymin, facecolor=AQUA, alpha=0.35,
                           edgecolor=AQUA, lw=2))
    _keys(ax, [(ex, ey)], AQUA)
    ax.text(bb.xmax + 1.5, ey, "stance ear,\nglued to the side;\nits v3 key in the\nnext column", fontsize=8.5,
            color=INK, va="center")
    ax.set_xlim(-30, 75)
    ax.set_ylim(-25, 175)
    ax.set_title("Tip rack: two keys 90 mm apart in one column", fontsize=10.5, color=INK)
    # 9-vial holder, its own frame: vial 1 at (0, 0), along -y; keys at (0, 0), (0, -225)
    ax = axes[1]
    cols = [c * 25.0 for c in (-1, 0, 1, 2)]
    rows = [-45.0 * r for r in (-1, 0, 1, 2, 3, 4, 5, 6)]
    _slots(ax, cols, rows)
    for i in range(9):
        ax.add_patch(plt.Circle((0, -33.0 * i), 16.7, facecolor=BLUE, alpha=0.18, edgecolor=BLUE, lw=2))
    ax.text(-19, -60, "9-vial\nholder\n33.4 x\n297 mm,\n35 mm\ntall", ha="right", va="center", fontsize=9, color=INK,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5))
    _keys(ax, [(0, 0), (0, -225)], ORANGE)
    ax.plot([0, 0], [-300, 30], color=INK, lw=1.2, ls="--")
    e, (ex, ey) = B.build_ear_vialholder()
    bb = e.val().BoundingBox()
    from shapely.geometry import Point
    plate = box(0, bb.ymin, bb.xmax, bb.ymax)
    for i in range(9):
        plate = plate.difference(Point(0, -33.0 * i).buffer(16.8, 64))
    draw_poly(ax, plate, facecolor=AQUA, alpha=0.35, edgecolor=AQUA, lw=2)
    _keys(ax, [(ex, ey)], AQUA)
    ax.text(bb.xmax + 1.5, ey, "stance ear\nat vial 5", fontsize=8.5, color=INK, va="center")
    ax.set_xlim(-45, 75)
    ax.set_ylim(-300, 45)
    ax.set_title("9-vial holder: two keys 225 mm apart in one column", fontsize=10.5, color=INK)
    for ax in axes:
        ax.set_aspect("equal")
        ax.set_xlabel("x (mm)", color=INK)
        ax.tick_params(colors=INK2)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axes[0].set_ylabel("y, along the slots (mm)", color=INK)
    h = [Rectangle((0, 0), 1, 1, facecolor=DECK, edgecolor=INK2), Rectangle((0, 0), 1, 1, facecolor=ORANGE),
         Rectangle((0, 0), 1, 1, facecolor=AQUA)]
    fig.legend(h, ["deck slot, 10.5 x 25 mm", "the part's own keys", "stance ear and its key"], loc="lower center",
               ncol=3, frameon=False, fontsize=9)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(HERE.parent / "img" / "plan_stance.png", dpi=150)


def _slots(ax, cols, rows):
    for cx in cols:
        for cy in rows:
            ax.add_patch(FancyBboxPatch((cx - 5.25 + 5.25, cy - 12.5 + 5.25), 0.0, 25 - 10.5,
                                        boxstyle="round,pad=5.25", facecolor=DECK, edgecolor=INK2, lw=0.6, zorder=0))


def _keys(ax, pts, col):
    for x, y in pts:
        ax.add_patch(FancyBboxPatch((x - 5.2 + 5.2, y - 12.4 + 5.2), 0.0, 24.8 - 10.4, boxstyle="round,pad=5.2",
                                    facecolor=col, edgecolor=INK, lw=0.8, zorder=3))


if __name__ == "__main__":
    fig_section()
    fig_plan()
