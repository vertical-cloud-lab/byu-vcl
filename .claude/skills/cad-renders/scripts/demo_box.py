#!/usr/bin/env python3
"""Smoke test for scene.py outside the repo it came from: a box with a hinged lid, a part lowered
into it, and a cutaway that opens only while the part is inside.

This file was written for the skill and is not part of the record. Everything it calls is: scene.py
is copied unchanged from the atomizer animations (byu-vcl c530765), and tess() and halve() are the
helpers from that branch's model.py, cut down to what a single part needs.

    PREVIEW=1 xvfb-run -a -s "-screen 0 1920x1080x24" python demo_box.py   # contact sheet -> /tmp/preview_demo_box.png
    xvfb-run -a -s "-screen 0 1920x1080x24" python demo_box.py             # out/demo_box.gif, out/mp4/demo_box.mp4, out/demo_box.json
"""
from __future__ import annotations

import cadquery as cq
import numpy as np
import pyvista as pv

import scene as SC

BLUE, ORANGE, STEEL = (0.30, 0.45, 0.75), (0.85, 0.55, 0.20), (0.62, 0.64, 0.67)


def _poly(shape, tol):
    verts, tris = shape.tessellate(tol, 0.3)
    if not tris:
        return None
    pts = np.array([(v.x, v.y, v.z) for v in verts], float)
    return pv.PolyData(pts, np.hstack([[3, *t] for t in tris]).astype(np.int64))


def tess(shape, tol=0.4, split_cut=False):
    """PyVista mesh of a CadQuery shape. With split_cut, (body, the cut faces lying on y = 0)."""
    body, cut = [], []
    for f in shape.Faces():
        p = _poly(f, tol)
        if p is None:
            continue
        bb = f.BoundingBox()
        if split_cut and f.geomType() == "PLANE" and abs(bb.ymin) < 1e-4 and abs(bb.ymax) < 1e-4:
            cut.append(p)
        else:
            body.append(p)

    def merge(ps):
        if not ps:
            return None
        m = pv.merge(ps, merge_points=False) if len(ps) > 1 else ps[0]
        return m.compute_normals(split_vertices=True, feature_angle=40, auto_orient_normals=False)

    return (merge(body), merge(cut)) if split_cut else merge(body)


def halve(shape):
    """Keep y >= 0: the camera looks from -y, so the cut faces point at it."""
    return shape.cut(cq.Solid.makeBox(6000, 3000, 6000, cq.Vector(-3000, -3000, -3000)))


body = cq.Workplane("XY").box(120, 80, 60, centered=(True, True, False)).faces(">Z").shell(-4).val()
lid = cq.Workplane("XY").box(120, 80, 4, centered=(True, True, False)).translate((0, 0, 60)).val()
part = cq.Workplane("XY").circle(10).extrude(40).val()
HINGE = (0, 40, 64)                     # the lid's back top edge

sc = SC.Scene("demo_box", "Demo: a box, its lid and a part")
# the cutaway, deferred: the whole box ("whole") and its front half removed ("half", cut faces tinted)
half, half_cut = tess(halve(body), split_cut=True)
sc.add("w:body", tess(body), BLUE, "body")
sc.add("body", half, BLUE, "body")
sc.add("body#cut", half_cut, SC.lighter(BLUE), "body", smooth_shading=False, ambient=0.55, diffuse=0.5,
       specular=0.0)
sc.cutrole.update({"w:body": "whole", "body": "half", "body#cut": "half"})
sc.cut_f["body"] = 0.0
sc.add("lid", tess(lid), ORANGE, "lid")
sc.add("part", tess(part), STEEL, "part")
sc.gmat["part"] = SC.T((0, 0, 160))
sc.cam = [(380, -420, 300), (0, 0, 50), (0, 0, 1)]


def open_lid(u):
    sc.gmat["lid"] = SC.R((1, 0, 0), -110 * u, HINGE)


def lower(u):
    sc.gmat["part"] = SC.T((0, 0, 160 - 152 * u))
    SC.set_cut(sc, SC.window(u, 0.35, 0.65), ["body"])      # open the cutaway as the part goes in


def close_lid(u):
    sc.gmat["lid"] = SC.R((1, 0, 0), -110 * (1 - u), HINGE)
    SC.set_cut(sc, 1 - u, ["body"])


sc.step("1 / 3", "Open the lid. It hinges up on its back edge.", 2.0, open_lid,
        labels=[("hinge", HINGE, (0.78, 0.30))])        # anchors are world points: pick one that does not move
sc.step("2 / 3", "Lower the part in. The box's front half is cut away while the part is inside.", 3.0, lower,
        labels=[("part", (10, 0, 30), (0.80, 0.55))], still=True)
sc.step("3 / 3", "Close the lid.", 2.0, close_lid)
sc.save()
