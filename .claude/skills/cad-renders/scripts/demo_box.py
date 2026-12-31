#!/usr/bin/env python3
"""Demo and smoke test: a box with a hinged lid, a part lowered into it, and a cutaway that opens only while the
part is inside. Needs only scene.py and cadmesh.py from this folder.

    PREVIEW=1 xvfb-run -a -s "-screen 0 1920x1080x24" python demo_box.py   # contact sheet -> /tmp/preview_demo_box.png
    xvfb-run -a -s "-screen 0 1920x1080x24" python demo_box.py             # out/demo_box.gif, out/mp4/demo_box.mp4, out/demo_box.json
"""
from __future__ import annotations

import cadquery as cq

import scene as SC
from cadmesh import add_cuttable, tess

BLUE, ORANGE, STEEL = (0.30, 0.45, 0.75), (0.85, 0.55, 0.20), (0.62, 0.64, 0.67)

# every dimension in one place (mm); in a real model, note each one's source next to it
P = dict(box_w=120, box_d=80, box_h=60, wall=4, lid_t=4, part_r=10, part_h=40, part_start_z=160)

body = cq.Workplane("XY").box(P["box_w"], P["box_d"], P["box_h"], centered=(True, True, False)).faces(">Z").shell(-P["wall"]).val()
lid = cq.Workplane("XY").box(P["box_w"], P["box_d"], P["lid_t"], centered=(True, True, False)).translate((0, 0, P["box_h"])).val()
part = cq.Workplane("XY").circle(P["part_r"]).extrude(P["part_h"]).val()
HINGE = (0, P["box_d"] / 2, P["box_h"] + P["lid_t"])          # the lid's back top edge
FLOOR_Z = P["wall"]                                            # inside floor of the box

sc = SC.Scene("demo_box", "Demo: a box, its lid and a part")
add_cuttable(sc, "body", body, BLUE, "body", SC.lighter)      # closed until set_cut() opens it
sc.add("lid", tess(lid), ORANGE, "lid")
sc.add("part", tess(part), STEEL, "part")
sc.gmat["part"] = SC.T((0, 0, P["part_start_z"]))
sc.cam = [(380, -420, 300), (0, 0, 50), (0, 0, 1)]


def open_lid(u):
    sc.gmat["lid"] = SC.R((1, 0, 0), -110 * u, HINGE)


def lower(u):
    sc.gmat["part"] = SC.T((0, 0, P["part_start_z"] - (P["part_start_z"] - FLOOR_Z) * u))
    SC.set_cut(sc, SC.window(u, 0.35, 0.65), ["body"])      # open the cutaway as the part goes in


def close_lid(u):
    sc.gmat["lid"] = SC.R((1, 0, 0), -110 * (1 - u), HINGE)
    SC.set_cut(sc, 1 - u, ["body"])


sc.step("1 / 3", "Open the lid. It hinges up on its back edge.", 2.0, open_lid,
        labels=[("hinge", HINGE, (0.78, 0.30))])        # anchors are world points: pick one that does not move
sc.step("2 / 3", "Lower the part in. The box's front half is cut away while the part is inside.", 3.0, lower,
        labels=[("part", (P["part_r"], 0, FLOOR_Z + P["part_h"] / 2), (0.80, 0.55))], still=True)
sc.step("3 / 3", "Close the lid.", 2.0, close_lid)
sc.save()
