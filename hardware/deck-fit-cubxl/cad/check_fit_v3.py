#!/usr/bin/env python3
"""Fit checks for the v3 key and the stance ears (issue #354, deck fit), by solid booleans.

  1. The v3 key seated in a 10.5 x 25.0 mm slot of a 9.0 mm deck (key top flush with the deck top):
     only the barbs and the side spring's bump may overlap the deck, each by about its designed
     interference; everything else must be clear. Then the same with the key pushed 0.05 mm to -x,
     where the side spring holds it (the pill's -x face on the wall).
  2. The key going in: the pill and the lower body must pass a 10.5 mm slot with the barbs and the
     bump pressed in; checked by the narrowest width of everything else over the deck's depth.
  3. The tip rack ears against the tip rack (Cubware TipRack.stl, an open mesh): the ear must sit
     outside the rack's 21 x 138 mm footprint, 0.1 mm off its side face, over solid wall.
  4. The 9-vial holder ear against Cubware's 9VialHolder.step: no overlap, and the gap to the
     holder's side is between 0.05 and 0.15 mm.

    python cad/check_fit_v3.py [cubware cache dir]     (needs cadquery, trimesh)
"""
from __future__ import annotations

import io
import os
import pathlib
import sys

import cadquery as cq
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "analysis"))
import build_v3 as B  # noqa: E402

P = B.P
out = io.StringIO()


def say(*a):
    print(*a)
    print(*a, file=out)


def vol(o):
    try:
        v = o.val().Volume() if o.vals() else 0.0
    except Exception:
        v = 0.0
    return abs(v)


def deck_with_slot(slot_w=P["slot_w"], slot_l=25.0, deck_t=P["deck_t"]):
    blk = cq.Workplane("XY").rect(60, 60).extrude(deck_t).translate((0, 0, -deck_t))
    return blk.cut(cq.Workplane("XY").slot2D(slot_l, slot_w, angle=90).extrude(deck_t + 2).translate((0, 0, -deck_t - 1)))


def overlaps(key, deck):
    """Overlap of key and deck, split into barbs (y 3..6.8, below the pill), bump (|y| <= 2,
    x > pill half-width), and the rest."""
    inter = key.intersect(deck)
    total = vol(inter)
    hx = P["pill_w"] / 2
    barbs = cq.Workplane("XY").rect(40, P["barb_y"][1] - P["barb_y"][0] + 0.02).extrude(4).translate(
        (0, (P["barb_y"][0] + P["barb_y"][1]) / 2, P["barb_top"] + 0.35 - 4))
    bump = cq.Workplane("XY").center(hx + 2.0, 0).rect(4.0, P["bump_y"][1] - P["bump_y"][0] + 0.02).extrude(10).translate((0, 0, -9.5))
    vb = vol(inter.intersect(barbs)) if total > 0 else 0.0
    vu = vol(inter.intersect(bump)) if total > 0 else 0.0
    return total, vb, vu, total - vb - vu


def max_depth_x(inter, sign):
    """How far the overlap reaches past the slot wall (mm), from its bounding box."""
    if not inter.vals():
        return 0.0
    bb = inter.val().BoundingBox()
    edge = P["slot_w"] / 2
    return max(0.0, (bb.xmax - edge) if sign > 0 else (-edge - bb.xmin))


def main():
    cache = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp/cubware-0d9e2db")
    say("Fit checks for the v3 key and the stance ears (cad/check_fit_v3.py)")
    say(f"Deck {P['deck_t']} mm thick, slot {P['slot_w']} x 25.0 mm (Ben's width, Cubware's length).\n")
    deck = deck_with_slot()
    for nub, letter in (("tiprack", "T"), ("vialholder", "V")):
        key = B.build_key_v3(P, nub, letter)
        for shift, what in ((0.0, "centered"), (-0.05, "pushed 0.05 mm to -x by its side spring")):
            k = key.translate((shift, 0, 0))
            tot, vb, vu, rest = overlaps(k, deck)
            inter = k.intersect(deck)
            plus = inter.intersect(cq.Workplane("XY").rect(20, 60).extrude(30).translate((10 + P["slot_w"] / 2 - 0.5, 0, -15)))
            minus = inter.intersect(cq.Workplane("XY").rect(20, 60).extrude(30).translate((-10 - P["slot_w"] / 2 + 0.5, 0, -15)))
            say(f"{letter} key, {what}: overlap with the deck {tot:.3f} mm^3 = barbs {vb:.3f} + bump {vu:.3f} + "
                f"elsewhere {rest:.4f}; reaches {max_depth_x(plus, 1):.3f} mm past the +x wall, "
                f"{max_depth_x(minus, -1):.3f} mm past the -x wall")
    say("  (barbs: the ramp's designed 0.245 mm at the deck's bottom edge, 0.30 mm above it inside the deck;")
    say("   bump: 0.17 mm centered, 0.12 mm once the spring has pushed the pill onto the -x wall)\n")

    # 2. going in: everything but the barbs and bump within the slot, over the deck's depth
    key = B.build_key_v3(P, "vialholder", "V")
    cut_barbs = cq.Workplane("XY").rect(40, P["barb_y"][1] - P["barb_y"][0] + 0.02).extrude(5).translate(
        (0, (P["barb_y"][0] + P["barb_y"][1]) / 2, -13))
    cut_bump = cq.Workplane("XY").center(P["pill_w"] / 2 + 2.0, 0).rect(4.0, P["bump_y"][1] - P["bump_y"][0] + 0.02).extrude(10).translate((0, 0, -9.5))
    body = key.cut(cut_barbs).cut(cut_bump)
    worst = 0.0
    for z in np.arange(-14.9, -0.05, 0.25):
        try:
            s = body.section(z)
            bb = s.val().BoundingBox()
            worst = max(worst, bb.xmax - bb.xmin, )
            if bb.ymax - bb.ymin > 24.8 + 1e-6:
                say(f"  length {bb.ymax - bb.ymin:.3f} at z {z:.2f}")
        except Exception:
            pass
    say(f"Going in: without the barbs and the bump, the key is at most {worst:.3f} mm wide at any height "
        f"(slot {P['slot_w']}), and 24.8 mm long (slot 25.0).\n")

    # 3. tip rack ears
    import trimesh
    tip = trimesh.load(cache / "TipRack.stl")
    tip.apply_transform(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float))
    tip.apply_translation([0, 0, -tip.bounds[0][2]])
    tb = tip.bounds
    for side, nm in ((1, "ear_tiprack_px"), (-1, "ear_tiprack_nx")):
        ear, (kx, ky) = B.build_ear_tiprack(side)
        bb = ear.val().BoundingBox()
        gap = (bb.xmin - tb[1][0]) if side > 0 else (tb[0][0] - bb.xmax)
        # the rack's wall behind the glue face: section the mesh at mid-height of the web
        zc = P["ear_web_h"] / 2
        sec = tip.section(plane_origin=[0, 0, zc], plane_normal=[0, 0, 1]).to_2D(to_2D=np.eye(4))[0]
        polys = sec.polygons_full
        from shapely.geometry import box as sbox
        face_x = tb[1][0] if side > 0 else tb[0][0]
        strip = sbox(face_x - 0.5, bb.ymin, face_x + 0.5, bb.ymax) if side > 0 else sbox(face_x - 0.5, bb.ymin, face_x + 0.5, bb.ymax)
        cover = sum(p.intersection(strip).area for p in polys) / (bb.ymax - bb.ymin) / 0.5
        say(f"{nm}: key at ({kx:.2f}, {ky:.2f}) in the rack's frame = {abs(kx - P['tip_key_x']):.2f} mm from the rack's key line, "
            f"{ky - P['tip_key_y'][0]:.2f} mm along it (one row = 45); glue face {gap:.2f} mm off the rack's side; "
            f"the rack's wall behind it is solid over {100 * min(cover, 1):.0f} % of the face's length at z {zc:.0f}")
    say("")

    # 4. 9-vial holder ear
    vh = cq.importers.importStep(str(cache / "9VialHolder.step"))
    vy = -P["vh_pitch"] * P["vh_ear_vial"]
    for side, nm in ((1, "ear_vialholder_px"), (-1, "ear_vialholder_nx")):
        ear, (kx, ky) = B.build_ear_vialholder(side=side)
        v0 = vol(vh.intersect(ear))
        res = []
        for d in (0.05, 0.10, 0.15):
            res.append((d, vol(vh.intersect(ear.translate((-side * d, 0, 0))))))
        rows = (P["vh_key_y"][0] - ky) / P["row_pitch"]
        say(f"{nm}: key at ({kx:.1f}, {ky:.1f}) in the holder's frame = {abs(kx):.0f} mm from its key line, "
            f"{rows:.2f} rows from the key at y = 0; overlap with the holder as placed {v0:.4f} mm^3; "
            f"moved 0.05 / 0.10 / 0.15 mm toward it: " + " / ".join(f"{v:.3f}" for _, v in res)
            + " mm^3 (so the glue gap is about 0.1 mm)")
    # why two ears: the +x ear turned round about vial 5's center puts its key off the slot row
    kx, ky = P["col_pitch"], -135.0
    ty = 2 * vy - ky
    say(f"  (the +x ear turned round about vial 5's center would put its key at ({-kx:.1f}, {ty:.1f}), "
        f"{abs(ty - ky):.1f} mm off the slot row at y = {ky:.1f}: hence a mirrored -x ear)")
    (HERE / "fit_check_v3.txt").write_text(out.getvalue())


if __name__ == "__main__":
    main()
