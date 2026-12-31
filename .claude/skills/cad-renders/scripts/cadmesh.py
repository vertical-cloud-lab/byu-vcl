"""CadQuery shapes to PyVista meshes, and deferred cutaways for scene.py.

    from cadmesh import tess, halve, add_cuttable

tess() meshes face by face and splits normals at hard edges (smooth shading over a welded mesh smears creases).
halve() keeps y >= 0, so a camera looking from -y sees the cut faces. add_cuttable() adds a part whole and halved,
so an animation can open the cutaway with scene.set_cut() only while the action is inside.
"""
from __future__ import annotations

import cadquery as cq
import numpy as np
import pyvista as pv

FEATURE_ANGLE = 40      # degrees: edges sharper than this get split normals (35-40 looked right in review)


def _poly(shape, tol):
    verts, tris = shape.tessellate(tol, 0.3)
    if not tris:
        return None
    pts = np.array([(v.x, v.y, v.z) for v in verts], float)
    return pv.PolyData(pts, np.hstack([[3, *t] for t in tris]).astype(np.int64))


def tess(shape, tol=0.4, split_cut=False):
    """PyVista mesh of a CadQuery shape (tol in model units). With split_cut: (body, the cut faces lying on y = 0)."""
    if isinstance(shape, cq.Workplane):
        shape = shape.val()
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
        return m.compute_normals(split_vertices=True, feature_angle=FEATURE_ANGLE, auto_orient_normals=False)

    return (merge(body), merge(cut)) if split_cut else merge(body)


def halve(shape, size=1e4):
    """Keep y >= 0: the camera looks from -y, so the cut faces point at it. `size` must exceed the model."""
    if isinstance(shape, cq.Workplane):
        shape = shape.val()
    return shape.cut(cq.Solid.makeBox(size, size / 2, size, cq.Vector(-size / 2, -size / 2, -size / 2)))


def add_cuttable(sc, name, shape, color, group, lighter, tol=0.4, cut_style=None):
    """Add `shape` twice: whole ("w:<name>") and halved with tinted cut faces ("<name>", "<name>#cut").
    The scene starts closed; scene.set_cut(sc, f, [group]) blends 0 (closed) -> 1 (cut open)."""
    half, half_cut = tess(halve(shape), tol, split_cut=True)
    style = cut_style or dict(smooth_shading=False, ambient=0.55, diffuse=0.5, specular=0.0)
    sc.add("w:" + name, tess(shape, tol), color, group)
    sc.add(name, half, color, group)
    sc.add(name + "#cut", half_cut, lighter(color), group, **style)
    sc.cutrole.update({"w:" + name: "whole", name: "half", name + "#cut": "half"})
    sc.cut_f[group] = 0.0
