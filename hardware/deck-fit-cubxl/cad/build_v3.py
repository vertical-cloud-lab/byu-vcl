#!/usr/bin/env python3
"""Deck keys v3 and stance ears for the CubXL tip rack and 9-vial holder (issue #354, deck fit).

Two fixes for the wobble that ../analysis/wobble_model.py finds, as printable parts:

key_v3   A drop-in replacement for the 3-dot key of 2026-11-23
         (deck_clip_key_v2_1_tri_w10.4_{tiprack,vialholder}). Same 10.4 x 24.8 mm pill, same T and V
         nubs, same place in the part. Changed only where the model says it must:
           - The latch pulls down on the 9.0 mm deck. The 3-dot key's 30-degree barb ramps meet the
             10.5 mm slot's bottom edge 9.46 mm down, so on Ben's 9.0 mm deck each key can lift
             0.46 mm before the latch does anything. v3's ramps start 0.21 mm further out, are
             35 degrees from vertical and meet that edge 8.65 mm down, so the edge already presses
             them in by 0.25 mm when the part is seated: the arms pull the key, and with it the part,
             down onto the deck. No free lift on decks from 8.65 to 9.45 mm thick.
           - The arms are 1.4 mm thick (1.3 before) and reach 0.75 mm higher, so the preload is a
             few newtons, not a few tenths; ../fea/run_fea_v3.py gives the numbers.
           - A side spring: a 0.65 mm beam cut into one long face of the pill, with a 0.22 mm bump,
             pushes the pill against the other wall of the slot, so the 0.1 mm of side play is gone.
             It bends elastically, so unlike a crush rib it doesn't wear away after a few insertions.
           - So that the thicker, taller arms still clear the 45-degree chamfer above them at full
             travel, the pill's straight sides end 5.4 mm down (5.7 before).
         Marked with its letter (T or V) at the +y end, as before, and a "3" at the -y end in place
         of the 3-dot key's three dimples.
ear_*    Stance ears (Ben's "three different points"): a short plate glued to the side of the part
         where it stands on the deck, with a triangle pocket for one more v3 key (V nub) in the next
         slot column, 25 mm across, at the middle row. That gives each part a three-point stance:
         its own two keys in one column, the ear's key in the next. Glued in place on the deck, so
         the ear lines up with the slot by itself. Needs the slot it uses to be free.
           ear_tiprack_px / _nx   for the tip rack's +x / -x side (its key line is 0.37 mm off its
                                  middle, so the two sides differ)
           ear_vialholder_px / _nx  for the 9-vial holder's +x / -x side, hugging vial 5. Mirror
                                  images: the slot row nearest vial 5 is 3 mm off its center, so
                                  one ear turned round would put its key 6 mm off the row

Frames. Key: z = 0 is the deck top (the key's top face), the pill's long axis is y, the spring is
on +x. Tip rack: Cubware's TipRack.stl turned upright, x 0..21, y 0..138, z 0..66; key centers
(10.13, 34.87) and (10.13, 124.87). 9-vial holder: Cubware's 9VialHolder.step as is, vial 1 at
(0, 0), vials along -y, keys at (0, 0) and (0, -225). Positions from ../analysis/wobble_model.py
(pocket centroids from the parts' own files).

Adapted from the capper v2 key builder, modules/electromagnetic-capper/v2/cad/build.py at ba2cc23
(branch claude/issue-354-20261123-2355): the nub, letter and pill construction are that file's.

    python cad/build_v3.py [outdir]          (needs cadquery; writes step/, stl/, stl/print/)
"""
from __future__ import annotations

import json
import math
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))

P = dict(
    # ---- the deck, as measured (Ben): 9.0 mm thick, slots 10.5 mm wide; Cubware's grid ----
    deck_t=9.0, slot_w=10.5, col_pitch=25.0, row_pitch=45.0,
    # ---- pill: the 3-dot key's outline ----
    pill_w=10.4, pill_l=24.8,
    pill_bottom=-5.4,       # straight locating sides from the top face down to here (3-dot key: -5.7)
    lower_w=9.8,            # below the pill: v2_1's 9.8 mm outline (round ends full depth, root block)
    spine_half=1.3, key_bottom=-15.0,
    # ---- latch arms: horizontal cantilevers along y, root at -y, barb at the free end ----
    arm_t=1.4,              # thickness in x (v2_1: 1.3)
    arm_out=5.11,           # outer face x (v2_1: 4.9)
    arm_top=-8.15,          # (v2_1: -8.9)
    arm_y=(-7.5, 6.8), arm_root_fillet=1.0,
    arm_travel=0.8,         # inward travel the chamfer above must clear (barb tip past a 10.4 mm slot: 0.61)
    # ---- barbs ----
    barb_top=-8.45,         # retention ramp starts here, at x = arm_out ...
    ramp_deg=35.0,          # ... going out and down at 35 degrees from vertical (v2_1: 30)
    barb_u=0.70,            # to x = arm_out + barb_u = 5.81
    barb_flat=0.25,         # vertical flat at the tip
    lead_deg=25.0,          # lead-in ramp below the tip, from vertical (v2_1: 30, same as the retention ramp)
    barb_y=(3.0, 6.8),
    # ---- side spring: a beam in the pill's +x face, fixed at both ends ----
    spring_gap_x=(3.80, 4.55),  # the slot cut behind the beam (0.75 mm wide); the beam is x 4.55..5.20 (0.65 mm)
    spring_y=(-7.0, 7.0),       # beam length 14 mm
    spring_gap_bottom=-7.0,     # the cut goes through the chamfer below, so the beam is free there
    bump_h=0.22,                # bump proud of the pill face: 10.62 mm across, in a 10.5 mm slot
    bump_y=(-2.0, 2.0), bump_z=(-4.8, -0.7), bump_lead=0.35,   # lead-in at the bump's bottom (z)
    # ---- nubs: Cubware's rounded triangle, (circumradius, corner radius, height); see the capper
    # v2 pocket fit (cad/pocket_fit_output.txt there) ----
    nub_tiprack=(3.133, 1.05, 1.8),     # T: tip rack pocket + 0.05 mm a side, 0.2 mm under its 2.0 roof
    nub_vialholder=(3.1, 1.1, 2.0),     # V: 9-vial holder pocket line to line (and the ears' pockets)
    nub_lead=0.3,
    letter_y=8.3, letter_h=3.6, letter_stroke=0.8, letter_depth=0.6, mark_y=-8.8,
    # ---- ears ----
    ear_t=4.0,              # plate thickness (z 0..4); pocket 2.1 deep from the bottom
    ear_len=34.0,           # along y, centered on the ear's key
    ear_out=6.5,            # plate runs to the key center + this (x)
    ear_gap=0.10,           # glue gap to the part
    ear_web_t=3.0, ear_web_h=28.0,      # glue wall up the part's side
    ear_rib_t=2.0,          # two gussets, at the plate's ends
    ear_pocket=(3.1, 1.1, 2.1),         # Cubware's pocket (9-vial holder's): R, r, depth
    # tip rack
    tip_x=(0.0, 21.0), tip_key_x=10.13, tip_key_y=(34.87, 124.87),
    # 9-vial holder
    vh_r=16.70, vh_pitch=33.0, vh_n=9, vh_key_y=(0.0, -225.0), vh_ear_vial=4,   # vial 5 (index 4)
    vh_web_deg=50.0, vh_web_h=15.0,     # the glue wall wraps the vial's disc +-50 degrees, below the 18 mm seat
)


# ---------------------------------------------------------------- shared pieces (capper v2 build.py)
def tri_prism(r, z0, z1, cx=0.0, cy=0.0, t=3.1, rot=0.0):
    """Cubware's rounded triangle: a sharp equilateral triangle of circumradius t, one corner toward
    -y (turned by rot degrees), grown all round by r, extruded from z0 to z1 at (cx, cy)."""
    pts = []
    for a in (-90.0, 30.0, 150.0):
        a = math.radians(a + rot)
        pts.append((cx + t * math.cos(a), cy + t * math.sin(a)))
    return cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().offset2D(r, "arc").extrude(z1 - z0)


def glyph(ch, cx, cy, p=P):
    """Outline(s) of an engraved T, V or 3 (strokes letter_stroke wide, letter_h tall), top toward +y."""
    h, s = p["letter_h"], p["letter_stroke"]
    a = h / 2
    if ch == "T":
        pts = [[(-a, a), (a, a), (a, a - s), (s / 2, a - s), (s / 2, -a), (-s / 2, -a), (-s / 2, a - s), (-a, a - s)]]
    elif ch == "V":
        pts = [[(-a, a), (-a + s, a), (0, -a + 1.15 * s), (a - s, a), (a, a), (s / 2, -a), (-s / 2, -a)]]
    elif ch == "3":
        w = 0.65 * h
        bars = [(-w / 2, a - s, w / 2, a), (-w / 2, -s / 2, w / 2, s / 2), (-w / 2, -a, w / 2, -a + s),
                (w / 2 - s, -a, w / 2, a)]
        pts = [[(x0, y0), (x1, y0), (x1, y1), (x0, y1)] for x0, y0, x1, y1 in bars]
    else:
        raise ValueError(ch)
    return [[(cx + x, cy + y) for x, y in poly] for poly in pts]


def engrave(body, ch, cx, cy, depth, p=P):
    for poly in glyph(ch, cx, cy, p):
        body = body.cut(cq.Workplane("XY").polyline(poly).close().extrude(depth + 0.5).translate((0, 0, -depth)))
    return body


# ---------------------------------------------------------------- key v3
def latch_numbers(p=P, deck_t=None, slot_w=None):
    """Where the barb ramp meets the slot's bottom edge, the barb's inward deflection there and at
    its tip, and the range of deck thickness with no free lift."""
    deck_t = p["deck_t"] if deck_t is None else deck_t
    slot_w = p["slot_w"] if slot_w is None else slot_w
    ta = math.tan(math.radians(p["ramp_deg"]))
    edge = slot_w / 2
    z_cross = p["barb_top"] - (edge - p["arm_out"]) / ta
    z_tip = p["barb_top"] - p["barb_u"] / ta
    seat = max(0.0, (p["arm_out"] + (p["barb_top"] + deck_t) * ta) - edge)   # barb pushed in this far, seated
    return dict(meets_edge_mm_down=-z_cross, seated_deflection=seat if -z_cross < deck_t else 0.0,
                free_lift=max(0.0, -z_cross - deck_t), tip_deflection=p["arm_out"] + p["barb_u"] - edge,
                no_lift_decks=(-z_cross, -z_tip))


def build_key_v3(p=P, nub="tiprack", letter="T", spring=True):
    w, l, wl = p["pill_w"], p["pill_l"], p["lower_w"]
    hx, hl = w / 2, wl / 2
    zb, rb = p["key_bottom"], p["pill_bottom"]
    # locating pill, z in [pill_bottom, 0], full stadium
    pill = cq.Workplane("XY").slot2D(l, w, angle=90).extrude(-rb).translate((0, 0, rb))
    # 45-degree flare under the round ends, back to the 9.8 mm outline (no overhang)
    d = hx - hl
    flare = (cq.Workplane("XY").workplane(offset=rb - d).slot2D(l, wl, angle=90)
             .workplane(offset=d).slot2D(l, w, angle=90).loft(ruled=True))
    # 45-degree chamfer from the pill flats to the spine, over the straight part
    drop = hx - p["spine_half"]
    zt = rb - drop
    mid = l - wl
    trans = (cq.Workplane("XY").workplane(offset=zt).rect(2 * p["spine_half"], mid)
             .workplane(offset=drop).rect(w, mid).loft())
    # round ends full depth (9.8 outline), spine
    ends = cq.Workplane("XY").slot2D(l, wl, angle=90).extrude(rb - d - zb).translate((0, 0, zb))
    ends = ends.cut(cq.Workplane("XY").rect(wl + 1, mid).extrude(rb - zb + 1).translate((0, 0, zb - 0.5)))
    spine = cq.Workplane("XY").rect(2 * p["spine_half"], mid).extrude(zt - zb).translate((0, 0, zb))
    key = pill.union(flare).union(trans).union(ends).union(spine)
    # latch arms
    at, ao, atop = p["arm_t"], p["arm_out"], p["arm_top"]
    y0, y1 = p["arm_y"]
    x_in = ao - at - p["arm_travel"]
    z_ch = rb - (hx - x_in)
    assert atop <= z_ch - 0.3, ("arm top must clear the chamfer at full travel", atop, z_ch)
    for s in (1, -1):
        arm = (cq.Workplane("XY").center(s * (ao - at / 2), (y0 + y1) / 2).rect(at, y1 - y0)
               .extrude(atop - zb).translate((0, 0, zb)))
        key = key.union(arm)
        # R1 plan-view fillet where the arm's inner face meets the root (the -y end)
        rf = p["arm_root_fillet"]
        xi = s * (ao - at)
        blk = cq.Workplane("XY").center(xi - s * rf / 2, y0 + rf / 2).rect(rf, rf).extrude(atop - zb).translate((0, 0, zb))
        cyl = cq.Workplane("XY").center(xi - s * rf, y0 + rf).circle(rf).extrude(atop - zb + 2).translate((0, 0, zb - 1))
        key = key.union(blk.cut(cyl))
        # the arm's root: fill between its outer face and the 9.8 mm root block, inside the pill's
        # outline (so inside the slot's round end too)
        fill = (cq.Workplane("XY").center(s * (ao - at / 2), y0 - 1.0).rect(at, 2.0)
                .extrude(atop - zb).translate((0, 0, zb)))
        fill = fill.intersect(cq.Workplane("XY").slot2D(l, w, angle=90).extrude(atop - zb).translate((0, 0, zb)))
        key = key.union(fill)
    # barbs: x-z profile, extruded over barb_y
    u, ta, tl = p["barb_u"], math.tan(math.radians(p["ramp_deg"])), math.tan(math.radians(p["lead_deg"]))
    zt_b = p["barb_top"]
    z_tip = zt_b - u / ta
    z_flat = z_tip - p["barb_flat"]
    z_bot = z_flat - u / tl
    assert z_bot > zb + 1.0
    by0, by1 = p["barb_y"]
    for s in (1, -1):
        prof = [(s * (ao - 0.3), min(zt_b + 0.3, atop)), (s * ao, zt_b), (s * (ao + u), z_tip),
                (s * (ao + u), z_flat), (s * ao, z_bot), (s * (ao - 0.3), z_bot)]
        barb = cq.Workplane("XZ").polyline(prof).close().extrude(-(by1 - by0)).translate((0, by0, 0))
        key = key.union(barb)
    if spring:
        gx0, gx1 = p["spring_gap_x"]
        sy0, sy1 = p["spring_y"]
        gb = p["spring_gap_bottom"]
        key = key.cut(cq.Workplane("XY").center((gx0 + gx1) / 2, (sy0 + sy1) / 2).rect(gx1 - gx0, sy1 - sy0)
                      .extrude(-gb + 1.0).translate((0, 0, gb)))
        # the bump: x-z profile with a lead-in at the bottom and a short ramp at the top
        bh, (bz0, bz1), bl = p["bump_h"], p["bump_z"], p["bump_lead"]
        prof = [(hx - 0.02, bz0), (hx + bh, bz0 + bl), (hx + bh, bz1 - 0.2), (hx - 0.02, bz1)]
        by0_, by1_ = p["bump_y"]
        bump = cq.Workplane("XZ").polyline(prof).close().extrude(-(by1_ - by0_)).translate((0, by0_, 0))
        key = key.union(bump)
    if nub is None:          # bare key, for the FEA (the nub and marks don't carry the latch's load)
        return key
    # nub, with a lead-in round its top
    t, r, h = p["nub_" + nub]
    nub_solid = tri_prism(r, -0.01, h, 0.0, 0.0, t=t).faces(">Z").edges().chamfer(p["nub_lead"])
    key = key.union(nub_solid)
    key = engrave(key, letter, 0.0, p["letter_y"], p["letter_depth"])
    key = engrave(key, "3", 0.0, p["mark_y"], p["letter_depth"])
    return key


# ---------------------------------------------------------------- ears
def _ear_pocket(cx, cy, p=P):
    R, r, depth = p["ear_pocket"]
    return tri_prism(r, -0.01, depth, cx, cy, t=R)


def build_ear_tiprack(side=+1, p=P):
    """Ear on the tip rack's +x (side=+1) or -x (side=-1) face, in the tip rack's frame."""
    kx = p["tip_key_x"] + side * p["col_pitch"]
    ky = sum(p["tip_key_y"]) / 2                 # the middle row between the rack's two keys
    face = p["tip_x"][1] if side > 0 else p["tip_x"][0]
    x_in = face + side * p["ear_gap"]
    x_out = kx + side * p["ear_out"]
    L = p["ear_len"]
    lo, hi = sorted((x_in, x_out))
    plate = cq.Workplane("XY").center((lo + hi) / 2, ky).rect(hi - lo, L).extrude(p["ear_t"]).edges("|Z").fillet(0.8)
    wlo, whi = sorted((x_in, x_in + side * p["ear_web_t"]))
    web = cq.Workplane("XY").center((wlo + whi) / 2, ky).rect(whi - wlo, L).extrude(p["ear_web_h"])
    ear = plate.union(web)
    # gussets at both ends of the plate: from the web's top down to the plate near the key
    for yy in (ky - L / 2 + p["ear_rib_t"] / 2, ky + L / 2 - p["ear_rib_t"] / 2):
        xw = x_in + side * p["ear_web_t"]
        xr = kx - side * 0.5
        tri = [(xw, p["ear_web_h"]), (xw, p["ear_t"] - 0.01), (xr, p["ear_t"] - 0.01)]
        rib = (cq.Workplane("XZ").polyline(tri).close().extrude(p["ear_rib_t"] / 2, both=True)
               .translate((0, yy, 0)))
        ear = ear.union(rib)
    ear = ear.cut(_ear_pocket(kx, ky))
    return ear, (kx, ky)


def build_ear_vialholder(p=P, side=+1):
    """Ear on the 9-vial holder's +x (side=+1) or -x (side=-1) side at vial 5, in the holder's
    frame. The -x ear is the +x one mirrored in x = 0, the holder's key line: its key stays on the
    row 3 mm from vial 5's center, which turning the +x ear round would not do."""
    R, n, pitch = p["vh_r"], p["vh_n"], p["vh_pitch"]
    vy = -pitch * p["vh_ear_vial"]                         # vial 5's center, y = -132
    rows = [p["vh_key_y"][0] - k * p["row_pitch"] for k in range(6)]
    ky = min(rows, key=lambda y: abs(y - vy))              # the slot row nearest vial 5: y = -135
    kx = p["col_pitch"]
    L = 2 * p["vh_r"] * math.sin(math.radians(p["vh_web_deg"] + 14))   # 30 mm: within vial 5's disc
    x_out = kx + p["ear_out"]
    plate = cq.Workplane("XY").center(x_out / 2, vy).rect(x_out, L).extrude(p["ear_t"]).edges("|Z").fillet(0.8)
    # glue wall: an annular sector round vial 5's disc, +-vh_web_deg, R+gap .. R+gap+web_t
    r0 = R + p["ear_gap"]
    r1 = r0 + p["ear_web_t"]
    a = p["vh_web_deg"]
    ring = (cq.Workplane("XY").center(0, vy).circle(r1).extrude(p["vh_web_h"])
            .cut(cq.Workplane("XY").center(0, vy).circle(r0).extrude(p["vh_web_h"] + 2).translate((0, 0, -1))))
    big = 3 * r1
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    wedge = cq.Workplane("XY").polyline([(0, vy), (big * ca, vy - big * sa), (big, vy), (big * ca, vy + big * sa)]).close().extrude(p["vh_web_h"])
    web = ring.intersect(wedge)
    ear = plate.union(web)
    # gussets at the plate's ends
    for yy in (vy - L / 2 + p["ear_rib_t"] / 2, vy + L / 2 - p["ear_rib_t"] / 2):
        xw = math.sqrt(max(r1 ** 2 - (yy - vy) ** 2, 0.0)) - 0.5
        xr = kx - 0.5
        tri = [(xw, p["vh_web_h"]), (xw, p["ear_t"] - 0.01), (xr, p["ear_t"] - 0.01)]
        rib = (cq.Workplane("XZ").polyline(tri).close().extrude(p["ear_rib_t"] / 2, both=True)
               .translate((0, yy, 0)))
        ear = ear.union(rib)
    # keep clear of the holder: its outline is the chain of R16.7 discs; cut them grown by the gap
    for k in range(n):
        ear = ear.cut(cq.Workplane("XY").center(0, -pitch * k).circle(r0).extrude(60).translate((0, 0, -5)))
    # and of its 5.2 mm necks between discs (inside the discs already), and nothing at x < 0
    ear = ear.cut(cq.Workplane("XY").center(-50, ky).rect(100, 200).extrude(60).translate((0, 0, -5)))
    ear = ear.cut(_ear_pocket(kx, ky))
    if side < 0:
        return ear.mirror("YZ"), (-kx, ky)
    return ear, (kx, ky)


# ---------------------------------------------------------------- export
def describe(nm, o):
    bb = o.val().BoundingBox()
    v = o.val()
    print(f"{nm:34s} valid {v.isValid()} solids {len(o.solids().vals())} bbox "
          f"{[round(c, 2) for c in (bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax)]} vol {v.Volume():.1f} mm^3")
    return bb


def export(o, name, outdir):
    for sub in ("step", "stl", os.path.join("stl", "print")):
        os.makedirs(os.path.join(outdir, sub), exist_ok=True)
    bb = describe(name, o)
    cq.exporters.export(o, os.path.join(outdir, "step", name + ".step"))
    cq.exporters.export(o, os.path.join(outdir, "stl", name + ".stl"), tolerance=0.01, angularTolerance=0.1)
    # on the bed: as drawn (top up), lowest point at z = 0, corner at the origin
    cq.exporters.export(o.translate((-bb.xmin, -bb.ymin, -bb.zmin)), os.path.join(outdir, "stl", "print", name + ".stl"),
                        tolerance=0.01, angularTolerance=0.1)


def parts(p=P):
    out = [("deck_key_v3_T_tiprack", build_key_v3(p, "tiprack", "T")),
           ("deck_key_v3_V_vialholder", build_key_v3(p, "vialholder", "V"))]
    e, _ = build_ear_tiprack(+1, p)
    out.append(("ear_tiprack_px", e))
    e, _ = build_ear_tiprack(-1, p)
    out.append(("ear_tiprack_nx", e))
    e, _ = build_ear_vialholder(p, +1)
    out.append(("ear_vialholder_px", e))
    e, _ = build_ear_vialholder(p, -1)
    out.append(("ear_vialholder_nx", e))
    return out


if __name__ == "__main__":
    outdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..")
    ln = latch_numbers()
    print("latch v3 on a {deck_t} mm deck, {slot_w} mm slot:".format(**P), json.dumps(ln))
    for nm, o in parts():
        export(o, nm, outdir)
    json.dump(P, open(os.path.join(HERE, "params_v3.json"), "w"), indent=1)
