"""The rePOWDER's measured outlet for v3's cutaway (issue 577): the water-cooled cone under the chamber and the stock
collection cup that hangs on its KF-50 clamp, from DAL's ``atomizer-collection-cup/`` at a pinned commit.

* The cone: ``cad/out/machine_cone_section.step``, measured on the machine (DAL ``atomizer-collection-cup/dims/``:
  flange 75.89 mm OD and bore 48.88 by calipers, the sealing face 240 mm above the floor by tape, Gage, 2026-12-04;
  the photo reads 243.7). Eleven solids: the KF-50 flange and neck, a side port, the funnel (210 mm across at the
  top), the water jacket, the 280 x 250 mm frame, two latches and two grips on the front, two water fittings.
* The stock cup: ``cad/parts.py`` ``stock_cup()``, the AMAZEMET glass cup in the layout DAL measured from photos and
  video frames (KF flange and neck, conical reducer, DN65 butterfly valve with its EPDM seat, top plate, borosilicate
  tube in a perforated guard, bottom plate, four tie rods). DAL marks many of its sizes +/- 10 %; its overall height
  (~225 mm) is a sum of parts, not measured directly.
* The joint: ``joint_hardware()``, the KF-50 centring ring and clamp.

Both are drawn in DAL's frame (z = 0 at the KF joint's mid-plane, the cone's sealing face at +2) and placed in the
rePOWDER model's frame (``vertical-lab/repowder/model.py``: mm, z up from the floor, the furnace on x = y = 0) at
JOINT_AT: on the model's outlet axis (CHUTE_X = 288) with the sealing face 240 mm above the floor. Each solid is cut
in half at y = 0 (the model's cutaway keeps y >= 0), the cut faces apart so they can be drawn lighter.

What doesn't match, and is left as found (README, "Sources"): the model's chamber is scaled from video (+/- 15 %) and
has a 104 mm hole over its outlet, where the measured cone's mouth is 210 mm across and its frame 280 x 250 mm, so the
frame runs 78 mm past the model's rounded end. The model's own outlet (its short chute, valve, clamp and container, and
its catch bowl and splash plate, all estimates) is replaced by these.

    python3 dal_outlet_v3.py            # fetch (sha256-checked), build, cache, and print the parts
"""
from __future__ import annotations

import hashlib
import importlib.util
import os
import pickle
import sys
import urllib.request
from pathlib import Path

import numpy as np

DAL_REPO = "vertical-cloud-lab/digital-alloy-lab"
DAL_SHA = "9a6deb637f3460eeaa9537e0d7b14a981966f7fd"          # DAL main, 2026-12-18 03:20 UTC
FILES = {   # local path under the cache: (path in DAL, sha256)
    "atomizer-collection-cup/cad/out/machine_cone_section.step":
        "39f50735d3ea20d024e511085f809e734a18e623163f3008ae3520c1d8cf1e56",
    "atomizer-collection-cup/params.py": "b8df0e2c41271dcf6c849bc37ea0afb748def1b862f2bf7391c18cb19c4fc174",
    "atomizer-collection-cup/cad/parts.py": "e23c80f3f9a30d9d8310f32d6f7ff7905d8faaefe9a8d90fc04d7562fdd8eba2",
}
CACHE = Path(os.environ.get("DAL_CACHE", "/tmp/v3/dal"))
Z_FACE = 240.0                         # the cone's sealing face above the floor (DAL params.Z_JOINT_FACE, measured)
RING_HALF = 2.0                        # half the KF-50 centring ring's squeezed thickness (DAL params KF50.ring_thk / 2)
JOINT_AT = np.array([288.0, 0.0, Z_FACE - RING_HALF])     # DAL's origin in the model frame

STEEL = (0.80, 0.81, 0.83)
STEEL_DK = (0.62, 0.63, 0.66)
BLACK = (0.06, 0.06, 0.07)
BRASS = (0.85, 0.70, 0.30)
# the cone's solids, in the STEP's order (checked against their bounding boxes in fetch_and_build)
CONE = [("cone flange and neck", STEEL), ("cone side port", STEEL), ("cone funnel", STEEL),
        ("cone water jacket", STEEL_DK), ("cone frame", STEEL_DK), ("cone latch L", BLACK), ("cone grip L", BLACK),
        ("cone latch R", BLACK), ("cone grip R", BLACK), ("cone water fitting L", BRASS),
        ("cone water fitting R", BRASS)]


def fetch() -> Path:
    """The three DAL files at DAL_SHA in CACHE, each checked against its sha256 (raw.githubusercontent.com, public)."""
    for rel, want in FILES.items():
        p = CACHE / rel
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != want:
            p.parent.mkdir(parents=True, exist_ok=True)
            url = f"https://raw.githubusercontent.com/{DAL_REPO}/{DAL_SHA}/{rel}"
            with urllib.request.urlopen(url, timeout=60) as r:
                data = r.read()
            got = hashlib.sha256(data).hexdigest()
            if got != want:
                raise RuntimeError(f"{rel}: sha256 {got} != {want}")
            p.write_bytes(data)
    return CACHE


def _poly(shape, tol=0.25):
    import pyvista as pv
    vs, tris = shape.tessellate(tol, 0.3)
    if not tris:
        return None
    pts = np.array([(v.x, v.y, v.z) for v in vs], float)
    faces = np.hstack([np.r_[3, t] for t in tris]).astype(np.int64)
    return pv.PolyData(pts, faces)


def _halve(solid, tol=0.25):
    """(body, cut) PolyData of the y >= 0 half of a cadquery solid: the faces on the plane y = 0 apart."""
    import cadquery as cq
    import pyvista as pv
    keep = cq.Solid.makeBox(4000, 2000, 4000, cq.Vector(-2000, 0, -2000))
    half = solid.intersect(keep)
    body, cut = [], []
    for f in half.Faces():
        bb = f.BoundingBox()
        on_cut = f.geomType() == "PLANE" and abs(bb.ymin) < 1e-4 and abs(bb.ymax) < 1e-4
        m = _poly(f, tol)
        if m is not None:
            (cut if on_cut else body).append(m)

    def merge(ms):
        if not ms:
            return None
        out = ms[0]
        for m in ms[1:]:
            out = out.merge(m)
        return out.clean().compute_normals(split_vertices=True, auto_orient_normals=False)
    return merge(body), merge(cut)


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def build() -> list[dict]:
    """[{name, body, cut, color}] in the rePOWDER model's frame, halved at y = 0."""
    import cadquery as cq
    root = fetch()
    out = []
    step = cq.importers.importStep(str(root / "atomizer-collection-cup/cad/out/machine_cone_section.step"))
    solids = step.val().Solids()
    if len(solids) != len(CONE):
        raise RuntimeError(f"cone STEP: {len(solids)} solids, expected {len(CONE)}")
    funnel = solids[2].BoundingBox()
    if abs(funnel.xmax - 105.0) > 1.5 or abs(funnel.zmax - 174.0) > 1.5:
        raise RuntimeError("cone STEP: solid 2 is not the funnel")
    parts = [(nm, s, col) for (nm, col), s in zip(CONE, solids)]
    # the stock cup and the joint (DAL's own code at the pinned commit: it imports params from its parent folder)
    sys.path.insert(0, str(root / "atomizer-collection-cup"))
    try:
        P = _load("params", root / "atomizer-collection-cup/params.py")
        D = _load("dal_cup_parts", root / "atomizer-collection-cup/cad/parts.py")
        cup = D.stock_cup()
        joint = D.joint_hardware()
    finally:
        sys.path.remove(str(root / "atomizer-collection-cup"))
    assert abs(P.Z_FLOOR - (RING_HALF - Z_FACE)) < 1e-6, "DAL's joint height changed"
    for nm, s, col, _mat in list(cup) + list(joint):
        parts.append((nm, s, tuple(col)))
    for nm, s, col in parts:
        solids_ = s.Solids() if hasattr(s, "Solids") else [s]
        bodies, cuts = [], []
        for so in solids_:
            b, c = _halve(so)
            if b is not None:
                bodies.append(b)
            if c is not None:
                cuts.append(c)
        if not bodies:
            continue
        body = bodies[0]
        for m in bodies[1:]:
            body = body.merge(m)
        cut = None
        for m in cuts:
            cut = m if cut is None else cut.merge(m)
        body = body.translate(tuple(JOINT_AT), inplace=False)
        cut = cut.translate(tuple(JOINT_AT), inplace=False) if cut is not None else None
        out.append(dict(name=nm, body=body, cut=cut, color=col))
    return out


def meshes() -> list[dict]:
    """build(), cached (pickled PolyData) under CACHE, keyed by the pinned commit."""
    f = CACHE / f"outlet_{DAL_SHA[:7]}.pkl"
    if f.exists():
        return pickle.loads(f.read_bytes())
    out = build()
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(pickle.dumps(out))
    return out


if __name__ == "__main__":
    for d in meshes():
        b = np.round(d["body"].bounds, 1)
        print(f"{d['name']:40s} tris {d['body'].n_cells:6d}  cut {0 if d['cut'] is None else d['cut'].n_cells:5d}  "
              f"x {b[0]}..{b[1]}  y {b[2]}..{b[3]}  z {b[4]}..{b[5]}")
